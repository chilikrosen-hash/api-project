import logging
from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field
from enum import Enum

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


tickets = []

class Priorty(Enum):
    HIGH  = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
class Status(Enum):
    OPEN  = "OPEN"
    CLOSE = "CLOSE"
    IN_PROGRES = "IN_PROGRES"


class Ticket_model(BaseModel):
    customer_name : str
    title : str 
    discription : str  = Field(min_length=5)
    priorty : Priorty



app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logging.info(request.method + " " + request.url.path + " -> "+ str(response.status_code))
                 
    print(response)
    return response



@app.get('/tickets/summary',status_code=200)

def get_summery():
    total_progres = [t for t in tickets if t["status"] == "IN_PROGRES"]
    total_close =  [t for t in tickets if t["status"] == "CLOSE"]
    total_open =  [t for t in tickets if t["status"] == "OPEN"]
    total_high_priorty =  [t for t in tickets if t["pritoy"] == "HIGH"]
    return { 
"total":len(tickets),
"open" : total_open,
"in_progres" : total_progres,
"close":total_close,
"high_priorty": total_high_priorty
    }

@app.post('/ticket',status_code=201)
def create_ticket(ticket : Ticket_model):
    new_id = max((t["id"] for t in tickets),default=0) +1
    try:
        new_ticket = {
        "id":new_id,
        "customer_name":ticket.customer_name,
        "title": ticket.title,
        "discription": ticket.discription,
        "priorty":ticket.priorty,
        "status":"OPEN"
        }
        tickets.append(new_ticket)
        return new_ticket
    except HTTPException:
        raise HTTPException(status_code=422,detail="problem whit provide a data")


@app.get('/ticket',status_code=201)
def get_ticket(status : str | None = None,priorty : str | None = None):
    try:
        if status != None and priorty != None:
            return [c for c in tickets if c["status"]== status and c["priorty"] == priorty]
        
        elif status != None and priorty == None:
            return [c for c in tickets if c["status"]== status ]
        
        elif status == None and priorty != None:
            return [c for c in tickets if c["priorty"] == priorty ]
        
        elif status == None and priorty == None:
            return tickets

    except HTTPException:
        raise HTTPException(status_code = 404,detail="not found")

@app.get('/ticket/{ticket_id}',status_code=200)

def get_ticket_by_id(ticket_id:int):
        ticket = [t for t in tickets if t["id"] == ticket_id]
        if not ticket:
            raise HTTPException(status_code=404,detail= "user not found")
        return ticket[0]


@app.put('/ticket/{ticket_id}/status',status_code=200)        

def change_status_by_id(ticket_id : int,status:Status):
    if status == "OPEN":
        raise HTTPException(status_code=409,detail="not allowed")
    for sta in tickets:
        if sta["id"] == ticket_id:
            if sta["status"] == "CLOSE":
                raise HTTPException(status_code=409,detail="not allowed")
            sta["status"] = status
            return "Update"
@app.delete('/tickets/{ticket_id}',status_code=200)

def delete_ticket_by_id(ticket_id : int):
    index_to_del = 0
    for t in tickets:
        if t["id"] == ticket_id:
            if t["status"] != "CLOSE":
                raise HTTPException(status_code=409,detail="not allowd")
            break
        index_to_del+=1
    tickets.pop(index_to_del - 1)
    return "deleted"


