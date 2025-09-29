from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Optional, Dict, Any
from langchain_openai import ChatOpenAI
import datetime
import json
import os

# Initialize OpenAI LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0,
    api_key=os.getenv("OPENAI_API_KEY")
)

# State Definition
class AMLState(TypedDict):
    transaction: Dict[str, Any]
    customer: Dict[str, Any]
    perception_data: Dict[str, Any]
    context_data: Dict[str, Any]
    news_data: Dict[str, Any]
    reasoning_data: Dict[str, Any]
    risk_data: Dict[str, Any]
    action_data: Dict[str, Any]
    audit_data: Dict[str, Any]
    learning_data: Dict[str, Any]
    final_risk_score: int
    decision_path: List[str]
    case_id: str

# Synchronous Agents
class PerceptionAgent:
    @staticmethod
    def process(state):
        tx = state["transaction"]
        customer = state["customer"]
        
        prompt = f"""Extract key patterns from this transaction data:
        Transaction: {json.dumps(tx, default=str)}
        Customer: {json.dumps(customer, default=str)}
        
        Identify: amounts, countries, parties, timing patterns, account age.
        Return structured findings as JSON."""
        
        response = llm.invoke(prompt)
        perception_data = {
            "raw_patterns": response.content,
            "amount_threshold": tx.get("amount", 0) > 10000,
            "new_account": customer.get("account_age_days", 0) < 30,
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        return {**state, 
                "perception_data": perception_data,
                "decision_path": state["decision_path"] + ["perception"]}

class ContextAgent:
    @staticmethod
    def process(state):
        tx = state["transaction"]
        
        high_risk_countries = ["IR", "KP", "SY", "CU", "MM", "RU", "AF"]
        tax_havens = ["KY", "VG", "BM", "PA", "MT", "AE", "LU", "CH"]
        
        prompt = f"""Analyze jurisdictional and entity context:
        Countries: {tx.get('origin_country')}, {tx.get('destination_country')}
        Parties: {tx.get('parties', [])}
        
        Assess: jurisdiction risk, entity types, regulatory environment."""
        
        response = llm.invoke(prompt)
        context_data = {
            "jurisdiction_analysis": response.content,
            "high_risk_jurisdiction": any(c in high_risk_countries for c in [tx.get("origin_country"), tx.get("destination_country")]),
            "tax_haven_involved": any(c in tax_havens for c in [tx.get("origin_country"), tx.get("destination_country")] + tx.get("intermediate_countries", [])),
            "entity_risk_flags": []
        }
        
        return {**state, 
                "context_data": context_data,
                "decision_path": state["decision_path"] + ["context"]}

class NewsAgent:
    @staticmethod
    def process(state):
        tx = state["transaction"]
        
        sanctioned_entities = ["sanctioned_russian_bank", "narcotics_cartel_xyz", "terror_group_abc"]
        
        prompt = f"""Check for sanctions and current events relevance:
        Parties: {tx.get('parties', [])}
        Countries: {tx.get('origin_country')}, {tx.get('destination_country')}
        
        Identify: sanctions matches, current geopolitical risks."""
        
        response = llm.invoke(prompt)
        news_data = {
            "sanctions_analysis": response.content,
            "sanction_hits": [p for p in tx.get("parties", []) if any(s in p.lower() for s in sanctioned_entities)],
            "geopolitical_risk": tx.get("origin_country") in ["RU", "IR", "KP"],
            "current_events_flags": []
        }
        
        return {**state, 
                "news_data": news_data,
                "decision_path": state["decision_path"] + ["news"]}

class ReasoningAgent:
    @staticmethod
    def process(state):
        tx = state["transaction"]
        customer = state["customer"]
        
        prompt = f"""Apply AML reasoning to identify suspicious patterns:
        
        Transaction: {json.dumps(tx, default=str)}
        Customer History: {len(customer.get('transaction_history', []))} previous transactions
        Context Flags: {state['context_data']}
        News Flags: {state['news_data']}
        
        Identify: structuring, layering, integration patterns, PEP indicators."""
        
        response = llm.invoke(prompt)
        
        # Structuring detection
        history = customer.get("transaction_history", [])
        structuring_risk = len(history) > 2 and all(h.get("amount", 0) < 10000 for h in history) and tx.get("amount", 0) < 10000
        
        # PEP detection
        pep_keywords = ["gov", "minister", "official", "president", "senator"]
        is_pep = any(keyword in customer.get("name", "").lower() for keyword in pep_keywords)
        
        reasoning_data = {
            "pattern_analysis": response.content,
            "structuring_detected": structuring_risk,
            "pep_status": is_pep,
            "layering_indicators": len(tx.get("intermediate_countries", [])) > 2,
            "suspicious_patterns": []
        }
        
        return {**state, 
                "reasoning_data": reasoning_data,
                "decision_path": state["decision_path"] + ["reasoning"]}

class RiskAgent:
    @staticmethod
    def process(state):
        risk_score = 0
        risk_factors = []
        
        # Sanctions (Critical)
        if state["news_data"]["sanction_hits"]:
            risk_score += 50
            risk_factors.append("SANCTIONS_HIT")
        
        # PEP Status (High)
        if state["reasoning_data"]["pep_status"]:
            risk_score += 30
            risk_factors.append("PEP_DETECTED")
        
        # High-risk jurisdiction (High)
        if state["context_data"]["high_risk_jurisdiction"]:
            risk_score += 25
            risk_factors.append("HIGH_RISK_JURISDICTION")
        
        # Structuring (Medium)
        if state["reasoning_data"]["structuring_detected"]:
            risk_score += 20
            risk_factors.append("STRUCTURING_PATTERN")
        
        # Tax haven (Medium)
        if state["context_data"]["tax_haven_involved"]:
            risk_score += 15
            risk_factors.append("TAX_HAVEN_ROUTE")
        
        # New account with large transaction (Medium)
        if state["perception_data"]["new_account"] and state["perception_data"]["amount_threshold"]:
            risk_score += 15
            risk_factors.append("NEW_ACCOUNT_LARGE_TX")
        
        # Complex routing (Low)
        if state["reasoning_data"]["layering_indicators"]:
            risk_score += 10
            risk_factors.append("COMPLEX_ROUTING")
        
        risk_data = {
            "calculated_score": min(risk_score, 100),
            "risk_factors": risk_factors,
            "risk_level": "HIGH" if risk_score >= 60 else "MEDIUM" if risk_score >= 30 else "LOW"
        }
        
        return {**state, 
                "risk_data": risk_data,
                "final_risk_score": min(risk_score, 100),
                "decision_path": state["decision_path"] + ["risk"]}

class ActionAgent:
    @staticmethod
    def process(state):
        risk_score = state["final_risk_score"]
        risk_factors = state["risk_data"]["risk_factors"]
        
        actions = []
        
        if risk_score >= 70 or "SANCTIONS_HIT" in risk_factors:
            actions.extend(["FILE_SAR", "FREEZE_ACCOUNT", "NOTIFY_AUTHORITIES"])
        elif risk_score >= 50:
            actions.extend(["FILE_SAR", "ENHANCED_MONITORING"])
        elif risk_score >= 30:
            actions.extend(["ENHANCED_DUE_DILIGENCE", "INCREASED_MONITORING"])
        else:
            actions.append("STANDARD_MONITORING")
        
        action_data = {
            "required_actions": actions,
            "sar_required": "FILE_SAR" in actions,
            "monitoring_level": "ENHANCED" if risk_score >= 30 else "STANDARD",
            "case_priority": "URGENT" if risk_score >= 70 else "HIGH" if risk_score >= 50 else "NORMAL"
        }
        
        return {**state, 
                "action_data": action_data,
                "decision_path": state["decision_path"] + ["action"]}

class AuditAgent:
    @staticmethod
    def process(state):
        audit_data = {
            "case_id": state["case_id"],
            "processing_timestamp": datetime.datetime.now().isoformat(),
            "decision_trail": state["decision_path"],
            "risk_calculation": {
                "final_score": state["final_risk_score"],
                "contributing_factors": state["risk_data"]["risk_factors"]
            },
            "actions_taken": state["action_data"]["required_actions"],
            "compliance_status": "COMPLIANT",
            "review_required": state["final_risk_score"] >= 50
        }
        
        return {**state, 
                "audit_data": audit_data,
                "decision_path": state["decision_path"] + ["audit"]}

class LearningAgent:
    @staticmethod
    def process(state):
        learning_data = {
            "case_patterns": {
                "transaction_type": state["transaction"].get("asset_type", "FIAT"),
                "risk_profile": state["risk_data"]["risk_level"],
                "primary_risk_factors": state["risk_data"]["risk_factors"][:3]
            },
            "model_confidence": 0.85,
            "feedback_required": state["final_risk_score"] in range(40, 60),
            "pattern_novelty": len(state["risk_data"]["risk_factors"]) > 3
        }
        
        return {**state, 
                "learning_data": learning_data,
                "decision_path": state["decision_path"] + ["learning"]}

# Workflow Construction
def create_aml_workflow():
    workflow = StateGraph(AMLState)
    
    # Add agent nodes (synchronous)
    workflow.add_node("perception", PerceptionAgent.process)
    workflow.add_node("context", ContextAgent.process)
    workflow.add_node("news", NewsAgent.process)
    workflow.add_node("reasoning", ReasoningAgent.process)
    workflow.add_node("risk", RiskAgent.process)
    workflow.add_node("action", ActionAgent.process)
    workflow.add_node("audit", AuditAgent.process)
    workflow.add_node("learning", LearningAgent.process)
    
    # Define workflow sequence
    workflow.set_entry_point("perception")
    workflow.add_edge("perception", "context")
    workflow.add_edge("context", "news")
    workflow.add_edge("news", "reasoning")
    workflow.add_edge("reasoning", "risk")
    workflow.add_edge("risk", "action")
    workflow.add_edge("action", "audit")
    workflow.add_edge("audit", "learning")
    workflow.add_edge("learning", END)
    
    return workflow.compile()

def run_aml_analysis(transaction: dict, customer: dict):
    """Execute AML analysis with specialized agents"""
    
    case_id = f"AML-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    initial_state = AMLState(
        transaction=transaction,
        customer=customer,
        perception_data={},
        context_data={},
        news_data={},
        reasoning_data={},
        risk_data={},
        action_data={},
        audit_data={},
        learning_data={},
        final_risk_score=0,
        decision_path=[],
        case_id=case_id
    )
    
    app = create_aml_workflow()
    result = app.invoke(initial_state)
    
    return result

def display_results(result):
    """Display formatted analysis results"""
    print(f"\n{'='*60}")
    print(f"AML ANALYSIS REPORT - Case ID: {result['case_id']}")
    print(f"{'='*60}")
    print(f"Final Risk Score: {result['final_risk_score']}/100 ({result['risk_data']['risk_level']})")
    print(f"Processing Path: {' → '.join(result['decision_path'])}")
    
    if result['risk_data']['risk_factors']:
        print(f"\nRisk Factors Identified:")
        for factor in result['risk_data']['risk_factors']:
            print(f"  • {factor}")
    
    print(f"\nRequired Actions:")
    for action in result['action_data']['required_actions']:
        print(f"  • {action}")
    
    if result['action_data']['sar_required']:
        print(f"\n🚨 SAR FILING REQUIRED - Priority: {result['action_data']['case_priority']}")
    
    print(f"\nCompliance Status: {result['audit_data']['compliance_status']}")
    
    return result

if __name__ == "__main__":
    # Load and process sample cases
    with open('sample_cases_agents.json', 'r') as f:
        cases = json.load(f)
    
    for idx, case in enumerate(cases, 1):
        print(f"\n{'='*80}")
        print(f"PROCESSING CASE {idx}: {case['scenario']}")
        print(f"{'='*80}")
        
        result = run_aml_analysis(case["transaction"], case["customer"])
        display_results(result)
        
        print(f"\nExpected Outcome: {case['expected_outcome']}")
        print(f"Actual Risk Level: {result['risk_data']['risk_level']}")
        print("="*80)
