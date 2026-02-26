"""Seed a minimal local demo dataset for manual development flows."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from uuid import uuid4

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))


async def run() -> None:
    """Populate the local database with a demo organization, gateway, board, user, and agent."""
    from app.db.session import async_session_maker, init_db
    from app.models.agents import Agent
    from app.models.boards import Board
    from app.models.gateways import Gateway
    from app.models.organization_members import OrganizationMember
    from app.models.organizations import Organization
    from app.models.users import User

    await init_db()
    async with async_session_maker() as session:
        demo_workspace_root = BACKEND_ROOT / ".tmp" / "openclaw-demo"

        org = Organization(name="Demo Organization")
        session.add(org)
        await session.commit()
        await session.refresh(org)

        gateway = Gateway(
            organization_id=org.id,
            name="Demo Gateway",
            url="http://localhost:8080",
            token=None,
            workspace_root=str(demo_workspace_root),
        )
        session.add(gateway)
        await session.commit()
        await session.refresh(gateway)

        board = Board(
            organization_id=org.id,
            name="Demo Board",
            slug="demo-board",
            gateway_id=gateway.id,
            board_type="goal",
            objective="Demo objective",
            success_metrics={"demo": True},
        )
        session.add(board)
        await session.commit()
        await session.refresh(board)

        user = User(
            clerk_user_id=f"demo-{uuid4()}",
            email="demo@example.com",
            name="Demo Admin",
            is_super_admin=True,
            active_organization_id=org.id,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        membership = OrganizationMember(
            organization_id=org.id,
            user_id=user.id,
            role="admin",
            all_boards_read=True,
            all_boards_write=True,
        )
        session.add(membership)
        await session.commit()

        lead = Agent(
            board_id=board.id,
            gateway_id=gateway.id,
            name="Lead Agent",
            status="online",
            is_board_lead=True,
        )
        session.add(lead)
        await session.commit()

        print(f"Organization: {org.id} ({org.name})")
        print(f"Gateway:      {gateway.id} ({gateway.name})")
        print(f"Board:        {board.id} ({board.name})")
        print(f"User:         {user.id} ({user.email})")
        print(f"Lead Agent:   {lead.id} ({lead.name})")
        print("Seed complete.")


if __name__ == "__main__":
    asyncio.run(run())
