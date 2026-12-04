import asyncio
from getpass import getpass
import os
from pathlib import Path
import sys

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.database import AsyncSessionLocal, close_db, init_db
from app.core.security import get_password_hash
from app.models import email_config, jd_status, scoring_status
from app.models.user import Role, User, UserRole, UserRoleAssociation


async def seed_roles_and_admin() -> None:
    await init_db()
    async with AsyncSessionLocal.begin() as db:
        await db.execute(text("SELECT pg_advisory_xact_lock(hashtext('hr-agent-demo-admin'))"))
        user = await db.scalar(select(User).where(User.username == "testuser"))
        if user is None:
            password = os.environ.get("HR_AGENT_ADMIN_PASSWORD") or getpass("Test administrator password: ")
            if not (12 <= len(password) and len(password.encode("utf-8")) <= 72):
                raise ValueError("Use at least 12 characters and at most 72 UTF-8 bytes.")
            user = User(
                username="testuser",
                email="testuser@example.com",
                full_name="Demo Administrator",
                hashed_password=get_password_hash(password),
                role=UserRole.ADMIN,
                is_superuser=True,
                is_verified=True,
            )
            db.add(user)
            await db.flush()
        elif not (user.is_active and user.is_superuser and user.role == UserRole.ADMIN):
            raise ValueError("An existing testuser account is not an active administrator.")

        await db.execute(
            insert(Role)
            .values([
                {"name": "普通用户", "description": "默认普通用户角色", "is_builtin": True},
                {"name": "超级管理员", "description": "系统超级管理员角色", "is_builtin": True},
            ])
            .on_conflict_do_nothing(index_elements=[Role.name])
        )
        role = await db.scalar(select(Role).where(Role.name == "超级管理员"))
        await db.execute(
            insert(UserRoleAssociation)
            .values(user_id=user.id, role_id=role.id)
            .on_conflict_do_nothing(index_elements=["user_id", "role_id"])
        )


async def main() -> None:
    try:
        await seed_roles_and_admin()
        print("Demo administrator ready. Sign in as testuser.")
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
