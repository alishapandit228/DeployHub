import sqlalchemy as sa
from alembic import op
revision="0002"
down_revision="0001"


def upgrade():
    op.create_table("github_accounts",sa.Column("user",sa.Integer,sa.ForeignKey("users.id"),primary_key=True),sa.Column("credentials",sa.Text,nullable=False),sa.Column("login",sa.String(100),nullable=False))
    op.create_table("webhook_events",sa.Column("delivery",sa.String(120),primary_key=True),sa.Column("created",sa.DateTime(timezone=True),nullable=False))
    op.create_table("settings",sa.Column("name",sa.String(64),primary_key=True),sa.Column("value",sa.Integer,nullable=False))
    op.create_table("usage_samples",sa.Column("id",sa.Integer,primary_key=True),sa.Column("project",sa.Integer,sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),sa.Column("created",sa.DateTime(timezone=True),nullable=False),sa.Column("data",sa.Text,nullable=False))
    op.create_index("ix_usage_samples_project","usage_samples",["project"])


def downgrade():
    for table in ("usage_samples","settings","webhook_events","github_accounts"):
        op.drop_table(table)
