"""Emil Preprocessor - Layer 0
Parses GPT response text and extracts structured claims with entities and initial confidence.
Also handles user data analysis and search context creation.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
import json
import re

from src.model_client import get_client
from .models import (
    PreprocessorOutput,
    PreprocessorInput,
    ResponseSections,
    HardwareContext,
    HardwareProfile,
    EntityExtraction,
    Claim,
    DataInfo,
    SearchContext
)
from .data_analyzer import DataAnalyzer
from .search_context_builder import SearchContextBuilder
from .user_papers_loader import UserPapersLoader


def parse_response_text(response_text: str) -> ResponseSections:
    """Parse the GPT response text into structured sections.
    
    Uses regex first, falls back to LLM if key sections are missing.
    """
    sections = ResponseSections()
    
    # Extract Brief Summary
    summary_match = re.search(r'##?\s*Brief Summary[:\s]*(.*?)(?=##|\Z)', response_text, re.DOTALL | re.IGNORECASE)
    if summary_match:
        sections.summary = summary_match.group(1).strip()
    
    # Extract Key Findings
    findings_match = re.search(r'##?\s*Key Findings[:\s]*(.*?)(?=##|\Z)', response_text, re.DOTALL | re.IGNORECASE)
    if findings_match:
        findings_text = findings_match.group(1)
        findings = re.findall(r'[-*•]?\s*(.+?)(?=\n[-*•]|\n\n|\Z)', findings_text, re.DOTALL)
        sections.key_findings = [f.strip() for f in findings if f.strip()]
    
    # Extract Tables
    tables_match = re.findall(r'\|.+\|', response_text)
    if tables_match:
        pass
    
    # Extract Conclusion
    conclusion_match = re.search(r'##?\s*(Conclusion|Practical interpretation)[:\s]*(.*?)(?=##|\Z)', response_text, re.DOTALL | re.IGNORECASE)
    if conclusion_match:
        sections.conclusion = conclusion_match.group(2).strip()
    
    # Check if critical sections are missing - use LLM fallback
    if not sections.summary and not sections.key_findings and not sections.conclusion:
        sections = _parse_sections_with_llm(response_text)
    
    return sections


def _parse_sections_with_llm(response_text: str) -> ResponseSections:
    """Fallback: Use LLM to parse response text into sections.
    
    Called when regex parsing fails to extract key sections.
    """
    sections = ResponseSections()
    
    try:
        client = get_client(layer='preprocessor')
        
        prompt = f"""Parse the following research response and extract these sections:
- Brief Summary
- Key Findings (list)
- Conclusion

Return a JSON object with this schema:
{{
  "summary": "brief summary text",
  "key_findings": ["finding 1", "finding 2"],
  "conclusion": "conclusion text"
}}

Response text to parse:
{response_text[:3000]}

Return ONLY valid JSON."""
        
        response = client.complete_json(prompt=prompt)
        import json
        data = json.loads(response)
        
        sections.summary = data.get("summary", "")
        sections.key_findings = data.get("key_findings", [])
        sections.conclusion = data.get("conclusion", "")
        
    except Exception as e:
        # If LLM fallback also fails, return empty sections
        pass
    
    return sections


def extract_claims_with_prompts(response_text: str, query: str) -> List[Claim]:
    """Use Gemini LLM to extract claims using extraction_guide.md rules."""
    
    try:
        with open('config/extraction_guide.md', 'r') as f:
            extraction_guide = f.read()
    except FileNotFoundError:
        extraction_guide = "Extract claims from the response text."
    
    system_prompt = f"""You are the Emil Preprocessor (Layer 0). 
Follow the extraction rules in extraction_guide.md exactly.

{extraction_guide}

Parse the response_text below and extract claims.
Return a JSON array of claims with this schema:
{{
  "claims": [
    {{
      "id": 0,
      "text": "claim text",
      "pmids": ["pmid1", "pmid2"],
      "claim_type": "method_param | finding | comparison | protocol_step",
      "entities": {{
        "genes": [],
        "cell_types": [],
        "methods": [],
        "parameters": {{}},
        "diseases": [],
        "compartments": []
      }},
      "initial_confidence": 0.0
    }}
  ]
}}

Response Text:
{response_text}

Query (for context):
{query}

Return ONLY valid JSON. No text before or after."""

    try:
        client = get_client(layer='preprocessor')
        response = client.complete_json(prompt=system_prompt)
        
        data = json.loads(response)
        claims_data = data.get('claims', [])
        
        claims = []
        for i, c in enumerate(claims_data):
            entities = c.get('entities', {})
            claim = Claim(
                id=i,
                text=c.get('text', ''),
                pmids=c.get('pmids', []),
                claim_type=c.get('claim_type', 'finding'),
                entities=EntityExtraction(
                    genes=entities.get('genes', []),
                    cell_types=entities.get('cell_types', []),
                    methods=entities.get('methods', []),
                    parameters=entities.get('parameters', {}),
                    diseases=entities.get('diseases', []),
                    compartments=entities.get('compartments', [])
                ),
                initial_confidence=c.get('initial_confidence', 0.0)
            )
            claims.append(claim)
        
        return claims
    except Exception as e:
        return []


def run_preprocessor(input_data: dict) -> dict:
    """
    Main entry point for Layer 0 Preprocessor.
    
    Args:
        input_data: {
            "query": str,
            "response_text": str,
            "pmids": List[str],
            "images": List[str],
            "raw_input": str,
            "user_data_path": Optional[str],  # NEW
            "user_papers": Optional[List[str]]   # NEW
        }
    
    Returns:
        Preprocessed output dict matching schema
    """
    query = input_data.get('query', '')
    response_text = input_data.get('response_text', '')
    images = input_data.get('images', [])
    raw_input = input_data.get('raw_input', '')
    user_data_path = input_data.get('user_data_path')
    user_papers_paths = input_data.get('user_papers', [])
    
    response_sections = parse_response_text(response_text)
    claims = extract_claims_with_prompts(response_text, query)
    
    data_analyzer = DataAnalyzer()
    data_info = data_analyzer.analyze(user_data_path)
    
    context_builder = SearchContextBuilder()
    search_context = context_builder.build(
        query=query,
        raw_input=raw_input,
        data_info=data_info,
        user_papers_paths=user_papers_paths
    )
    
    papers_loader = UserPapersLoader()
    user_papers_context = papers_loader.load_papers(user_papers_paths)
    user_papers_loaded = len(user_papers_context) > 0 and any(p.get("success", False) for p in user_papers_context)
    
    output = PreprocessorOutput(
        query=query,
        response_sections=response_sections,
        claims=claims,
        images=images,
        hardware_context=HardwareContext(
            source="file" if not user_data_path else "user_specified",
            profile=HardwareProfile()
        ),
        search_context=search_context,
        user_data_info=data_info,
        user_papers_loaded=user_papers_loaded,
        user_papers_context=user_papers_context
    )
    
    return output.model_dump()


if __name__ == '__main__':
    test_input = {
        "query": "Which normalization and batch correction methods are used in lupus single-cell RNA-seq?",
        "response_text": "Brief Summary: Standard normalization involves LogNormalize... Key Findings: BBKNN and Harmony are preferred (PMID: 32747814, 35563556). Conclusion: Batch correction is essential.",
        "pmids": ["32747814", "35563556"],
        "images": [],
        "raw_input": "",
        "user_data_path": None,
        "user_papers": []
    }
    
    result = run_preprocessor(test_input)
    print(json.dumps(result, indent=2))