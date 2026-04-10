from fastapi import APIRouter, HTTPException
from backend.services.contract_store import delete_analysis, get_analysis, list_contracts

router = APIRouter(prefix="/contracts", tags=["contracts"])

@router.get("/")
async def list_contracts_route():
    """List all analyzed contracts"""
    return list_contracts()

@router.get("/{contract_id}")
async def get_contract_analysis(contract_id: str):
    """Get full contract analysis"""
    analysis = get_analysis(contract_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Contract not found")
    return analysis

@router.get("/{contract_id}/clauses")
async def get_contract_clauses(contract_id: str):
    """Get clauses for a specific contract"""
    analysis = get_analysis(contract_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Contract not found")
    return analysis.get("clauses", [])

@router.get("/{contract_id}/risks")
async def get_contract_risks(contract_id: str):
    """Get risk assessment for a specific contract"""
    analysis = get_analysis(contract_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Contract not found")
    return analysis.get("risks", [])

@router.delete("/{contract_id}")
async def delete_contract(contract_id: str):
    """Delete a contract analysis"""
    deleted = delete_analysis(contract_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Contract not found")
    return {"status": "deleted"}
