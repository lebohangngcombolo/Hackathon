from fastapi import Header, HTTPException
from typing import Optional, Dict

# Simple stub for demo purposes. Replace with real auth/JWT.
async def get_current_user(
    x_role: Optional[str] = Header(default=None, convert_underscores=False),
    x_user_id: Optional[str] = Header(default=None, convert_underscores=False),
) -> Dict:
    if not x_role or not x_user_id:
        raise HTTPException(status_code=401, detail="Missing auth headers: X-Role and X-User-Id")
    return {"role": x_role, "user_id": int(x_user_id)} 