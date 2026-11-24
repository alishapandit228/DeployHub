from alembic import op
import sqlalchemy as sa

revision="0001"
down_revision=None


def upgrade():
    op.create_table("users",sa.Column("id",sa.Integer,primary_key=True),sa.Column("email",sa.String(254),unique=True,nullable=False),sa.Column("password",sa.Text,nullable=False),sa.Column("admin",sa.Boolean,nullable=False))
    op.create_table("sessions",sa.Column("id",sa.String(64),primary_key=True),sa.Column("user",sa.Integer,sa.ForeignKey("users.id"),nullable=False),sa.Column("refresh",sa.String(64),nullable=False),sa.Column("expires",sa.Float,nullable=False))
    op.create_table("projects",sa.Column("id",sa.Integer,primary_key=True),sa.Column("owner",sa.Integer,sa.ForeignKey("users.id"),nullable=False),sa.Column("slug",sa.String(50),nullable=False,unique=True),sa.Column("source",sa.Text,nullable=False),sa.Column("branch",sa.Text,nullable=False),sa.Column("config",sa.Text,nullable=False),sa.Column("secrets",sa.Text,nullable=False),sa.Column("live",sa.Integer),sa.Column("suspended",sa.Boolean,nullable=False))
    op.create_table("deployments",sa.Column("id",sa.Integer,primary_key=True),sa.Column("project",sa.Integer,sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),sa.Column("state",sa.String(32),nullable=False),sa.Column("created",sa.DateTime(timezone=True),nullable=False),sa.Column("finished",sa.DateTime(timezone=True)),sa.Column("commit",sa.String(64)),sa.Column("framework",sa.String(32)),sa.Column("config",sa.Text,nullable=False),sa.Column("secrets",sa.Text,nullable=False),sa.Column("image",sa.Text),sa.Column("container",sa.Text),sa.Column("cancel",sa.Boolean,nullable=False),sa.Column("request_key",sa.Text),sa.UniqueConstraint("project","request_key"))
    op.create_table("build_logs",sa.Column("id",sa.Integer,primary_key=True),sa.Column("deployment",sa.Integer,sa.ForeignKey("deployments.id",ondelete="CASCADE"),nullable=False),sa.Column("created",sa.DateTime(timezone=True),nullable=False),sa.Column("message",sa.Text,nullable=False))
    op.create_index("ix_build_logs_deployment","build_logs",["deployment"])
    op.create_table("audit",sa.Column("id",sa.Integer,primary_key=True),sa.Column("user",sa.Integer),sa.Column("event",sa.Text,nullable=False),sa.Column("created",sa.DateTime(timezone=True),nullable=False))


def downgrade():
    for table in ("audit","build_logs","deployments","projects","sessions","users"):
        op.drop_table(table)
