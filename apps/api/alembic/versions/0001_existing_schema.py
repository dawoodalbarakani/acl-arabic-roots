"""Record the existing ACL roots schema as the migration baseline."""
revision = '0001_existing_schema'
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    # Existing database is already initialized from database/schema.sql.
    pass
def downgrade():
    # Baseline downgrade intentionally does not drop established lexicon data.
    pass
