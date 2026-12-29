from pydantic import BaseModel, Field
 
class RefundRequest(BaseModel):
    order_id: str
    amount: float = Field(
        gt=0,
        le=10000
    )
    reason: str
 
# Valid request
request = RefundRequest(
    order_id="ORD101",
    amount=2500,
    reason="Damaged product"
)
 
print(request)
 
# Invalid request
try:
    request = RefundRequest(
        order_id="ORD102",
        amount=-500,
        reason="Refund"
    )
except Exception as e:
    print("Validation Error:", e)