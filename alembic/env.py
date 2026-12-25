from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import Base
from app.core.config import settings

# Import all models to register them with SQLAlchemy Base
import app.models.user
import app.models.role
import app.models.product
import app.models.raw_material
import app.models.supplier
import app.models.warehouse
import app.models.inventory
import app.models.inventory_transaction
import app.models.sales_order
import app.models.sales_order_line
import app.models.purchase_requisition
import app.models.purchase_requisition_line
import app.models.purchase_order
import app.models.purchase_order_line
import app.models.goods_receipt
import app.models.goods_receipt_line
import app.models.bill_of_material
import app.models.production_order
import app.models.production_order_material
import app.models.work_order
import app.models.quality_check
import app.models.invoice
import app.models.payment
import app.models.audit_log
import app.models.ai_conversation
import app.models.ai_recommendation

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata

# Override the sqlalchemy.url from .env
# "%" is special to configparser, so escape it (URL-encoded passwords contain it)
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace("%", "%%"))


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()