from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime
import csv
import json
import io
from app.db.session import get_db
from app.db import models
from pydantic import BaseModel

router = APIRouter(prefix="/api/data-import", tags=["data-import"])

class ImportResult(BaseModel):
    success: bool
    records_imported: int
    errors: List[str]
    message: str

class PortfolioImportRecord(BaseModel):
    stock_symbol: str
    stock_name: str
    quantity: float
    entry_price: float
    entry_date: str
    exit_price: float | None = None
    exit_date: str | None = None

@router.post("/portfolio/csv", response_model=ImportResult)
async def import_portfolio_csv(
    file: UploadFile = File(...),
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Import portfolio holdings from Groww CSV export.
    
    Expected CSV format:
    stock_symbol,stock_name,quantity,entry_price,entry_date,exit_price,exit_date
    RELIANCE.NS,Reliance Industries,10,2400.00,2026-01-15,,
    TCS.NS,Tata Consultancy Services,5,3500.00,2026-02-20,3600.00,2026-07-10
    """
    try:
        contents = await file.read()
        csv_data = contents.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_data))
        
        imported_count = 0
        errors = []
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                # Validate required fields
                if not all(key in row for key in ['stock_symbol', 'quantity', 'entry_price', 'entry_date']):
                    errors.append(f"Row {row_num}: Missing required fields")
                    continue
                
                # Check if stock exists, if not create it
                stock = db.query(models.Stock).filter(
                    models.Stock.symbol == row['stock_symbol']
                ).first()
                
                if not stock:
                    stock = models.Stock(
                        symbol=row['stock_symbol'],
                        name=row.get('stock_name', row['stock_symbol']),
                        exchange='NSE',
                        sector='Unknown'
                    )
                    db.add(stock)
                    db.flush()
                
                # Parse dates
                entry_date = datetime.strptime(row['entry_date'], '%Y-%m-%d')
                exit_date = None
                if row.get('exit_date') and row['exit_date'].strip():
                    exit_date = datetime.strptime(row['exit_date'], '%Y-%m-%d')
                
                # Check if holding already exists
                existing_holding = db.query(models.Portfolio).filter(
                    models.Portfolio.user_id == user_id,
                    models.Portfolio.stock_symbol == row['stock_symbol'],
                    models.Portfolio.entry_date == entry_date
                ).first()
                
                if existing_holding:
                    # Update existing holding
                    existing_holding.quantity = float(row['quantity'])
                    existing_holding.entry_price = float(row['entry_price'])
                    if row.get('exit_price') and row['exit_price'].strip():
                        existing_holding.exit_price = float(row['exit_price'])
                    if exit_date:
                        existing_holding.exit_date = exit_date
                else:
                    # Create new holding
                    holding = models.Portfolio(
                        user_id=user_id,
                        stock_symbol=row['stock_symbol'],
                        quantity=float(row['quantity']),
                        entry_price=float(row['entry_price']),
                        entry_date=entry_date,
                        exit_price=float(row['exit_price']) if row.get('exit_price') and row['exit_price'].strip() else None,
                        exit_date=exit_date
                    )
                    db.add(holding)
                    
                    # Create buy transaction
                    transaction = models.Transaction(
                        user_id=user_id,
                        stock_symbol=row['stock_symbol'],
                        transaction_type='buy',
                        quantity=float(row['quantity']),
                        price=float(row['entry_price']),
                        transaction_date=entry_date
                    )
                    db.add(transaction)
                    
                    # Create sell transaction if exit data exists
                    if row.get('exit_price') and row['exit_price'].strip() and exit_date:
                        sell_transaction = models.Transaction(
                            user_id=user_id,
                            stock_symbol=row['stock_symbol'],
                            transaction_type='sell',
                            quantity=float(row['quantity']),
                            price=float(row['exit_price']),
                            transaction_date=exit_date
                        )
                        db.add(sell_transaction)
                
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
                continue
        
        db.commit()
        
        return ImportResult(
            success=True,
            records_imported=imported_count,
            errors=errors,
            message=f"Successfully imported {imported_count} portfolio holdings"
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to import CSV: {str(e)}")

@router.post("/portfolio/json", response_model=ImportResult)
async def import_portfolio_json(
    file: UploadFile = File(...),
    user_id: int = 1,  # TODO: Get from auth
    db: Session = Depends(get_db)
):
    """
    Import portfolio holdings from Groww JSON export.
    
    Expected JSON format:
    {
        "holdings": [
            {
                "stock_symbol": "RELIANCE.NS",
                "stock_name": "Reliance Industries",
                "quantity": 10,
                "entry_price": 2400.00,
                "entry_date": "2026-01-15",
                "exit_price": null,
                "exit_date": null
            }
        ]
    }
    """
    try:
        contents = await file.read()
        data = json.loads(contents.decode('utf-8'))
        
        if 'holdings' not in data:
            raise HTTPException(status_code=400, detail="Invalid JSON format: 'holdings' key not found")
        
        imported_count = 0
        errors = []
        
        for idx, holding_data in enumerate(data['holdings'], start=1):
            try:
                # Validate required fields
                required_fields = ['stock_symbol', 'quantity', 'entry_price', 'entry_date']
                if not all(field in holding_data for field in required_fields):
                    errors.append(f"Record {idx}: Missing required fields")
                    continue
                
                # Check if stock exists, if not create it
                stock = db.query(models.Stock).filter(
                    models.Stock.symbol == holding_data['stock_symbol']
                ).first()
                
                if not stock:
                    stock = models.Stock(
                        symbol=holding_data['stock_symbol'],
                        name=holding_data.get('stock_name', holding_data['stock_symbol']),
                        exchange='NSE',
                        sector='Unknown'
                    )
                    db.add(stock)
                    db.flush()
                
                # Parse dates
                entry_date = datetime.strptime(holding_data['entry_date'], '%Y-%m-%d')
                exit_date = None
                if holding_data.get('exit_date'):
                    exit_date = datetime.strptime(holding_data['exit_date'], '%Y-%m-%d')
                
                # Check if holding already exists
                existing_holding = db.query(models.Portfolio).filter(
                    models.Portfolio.user_id == user_id,
                    models.Portfolio.stock_symbol == holding_data['stock_symbol'],
                    models.Portfolio.entry_date == entry_date
                ).first()
                
                if existing_holding:
                    # Update existing holding
                    existing_holding.quantity = float(holding_data['quantity'])
                    existing_holding.entry_price = float(holding_data['entry_price'])
                    if holding_data.get('exit_price'):
                        existing_holding.exit_price = float(holding_data['exit_price'])
                    if exit_date:
                        existing_holding.exit_date = exit_date
                else:
                    # Create new holding
                    holding = models.Portfolio(
                        user_id=user_id,
                        stock_symbol=holding_data['stock_symbol'],
                        quantity=float(holding_data['quantity']),
                        entry_price=float(holding_data['entry_price']),
                        entry_date=entry_date,
                        exit_price=float(holding_data['exit_price']) if holding_data.get('exit_price') else None,
                        exit_date=exit_date
                    )
                    db.add(holding)
                    
                    # Create buy transaction
                    transaction = models.Transaction(
                        user_id=user_id,
                        stock_symbol=holding_data['stock_symbol'],
                        transaction_type='buy',
                        quantity=float(holding_data['quantity']),
                        price=float(holding_data['entry_price']),
                        transaction_date=entry_date
                    )
                    db.add(transaction)
                    
                    # Create sell transaction if exit data exists
                    if holding_data.get('exit_price') and exit_date:
                        sell_transaction = models.Transaction(
                            user_id=user_id,
                            stock_symbol=holding_data['stock_symbol'],
                            transaction_type='sell',
                            quantity=float(holding_data['quantity']),
                            price=float(holding_data['exit_price']),
                            transaction_date=exit_date
                        )
                        db.add(sell_transaction)
                
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Record {idx}: {str(e)}")
                continue
        
        db.commit()
        
        return ImportResult(
            success=True,
            records_imported=imported_count,
            errors=errors,
            message=f"Successfully imported {imported_count} portfolio holdings"
        )
        
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to import JSON: {str(e)}")

@router.get("/template/csv")
async def download_csv_template():
    """
    Download CSV template for portfolio import.
    """
    from fastapi.responses import StreamingResponse
    
    template = "stock_symbol,stock_name,quantity,entry_price,entry_date,exit_price,exit_date\n"
    template += "RELIANCE.NS,Reliance Industries,10,2400.00,2026-01-15,,\n"
    template += "TCS.NS,Tata Consultancy Services,5,3500.00,2026-02-20,3600.00,2026-07-10\n"
    
    return StreamingResponse(
        io.StringIO(template),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=portfolio_import_template.csv"}
    )

@router.get("/template/json")
async def download_json_template():
    """
    Download JSON template for portfolio import.
    """
    from fastapi.responses import JSONResponse
    
    template = {
        "holdings": [
            {
                "stock_symbol": "RELIANCE.NS",
                "stock_name": "Reliance Industries",
                "quantity": 10,
                "entry_price": 2400.00,
                "entry_date": "2026-01-15",
                "exit_price": None,
                "exit_date": None
            },
            {
                "stock_symbol": "TCS.NS",
                "stock_name": "Tata Consultancy Services",
                "quantity": 5,
                "entry_price": 3500.00,
                "entry_date": "2026-02-20",
                "exit_price": 3600.00,
                "exit_date": "2026-07-10"
            }
        ]
    }
    
    return JSONResponse(
        content=template,
        headers={"Content-Disposition": "attachment; filename=portfolio_import_template.json"}
    )
