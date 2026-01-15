"""initial schema

Revision ID: 001_initial
Revises: 
Create Date: 2026-01-04 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create jobs table
    op.create_table(
        'jobs',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED', name='jobstatus'), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('config', sa.JSON(), nullable=True),
        sa.Column('progress', sa.Integer(), nullable=True),
        sa.Column('total_runs', sa.Integer(), nullable=True),
        sa.Column('current_run', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for jobs table
    op.create_index('ix_jobs_status', 'jobs', ['status'])
    op.create_index('ix_jobs_created_at', 'jobs', ['created_at'])
    op.create_index('ix_jobs_status_created', 'jobs', ['status', 'created_at'])
    
    # Create experiment_results table
    op.create_table(
        'experiment_results',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('job_id', sa.String(), nullable=True),
        sa.Column('function_name', sa.String(), nullable=True),
        sa.Column('dimension', sa.Integer(), nullable=True),
        sa.Column('variant', sa.String(), nullable=True),
        sa.Column('language', sa.String(), nullable=True),
        sa.Column('run_index', sa.Integer(), nullable=True),
        sa.Column('seed', sa.Integer(), nullable=True),
        sa.Column('best_fitness', sa.Float(), nullable=True),
        sa.Column('execution_time_ms', sa.Float(), nullable=True),
        sa.Column('function_evaluations', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for experiment_results table
    op.create_index('ix_experiment_results_job_id', 'experiment_results', ['job_id'])
    op.create_index('ix_experiment_results_function_name', 'experiment_results', ['function_name'])
    op.create_index('ix_experiment_results_job_function', 'experiment_results', ['job_id', 'function_name', 'dimension'])
    
    # Create convergence_history table
    op.create_table(
        'convergence_history',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('job_id', sa.String(), nullable=True),
        sa.Column('function_name', sa.String(), nullable=True),
        sa.Column('dimension', sa.Integer(), nullable=True),
        sa.Column('variant', sa.String(), nullable=True),
        sa.Column('language', sa.String(), nullable=True),
        sa.Column('run_index', sa.Integer(), nullable=True),
        sa.Column('iteration', sa.Integer(), nullable=True),
        sa.Column('best_fitness', sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for convergence_history table
    op.create_index('ix_convergence_job_id', 'convergence_history', ['job_id'])
    op.create_index('ix_convergence_composite', 'convergence_history', 
                   ['job_id', 'function_name', 'dimension', 'language', 'run_index'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('ix_convergence_composite', table_name='convergence_history')
    op.drop_index('ix_convergence_job_id', table_name='convergence_history')
    op.drop_table('convergence_history')
    
    op.drop_index('ix_experiment_results_job_function', table_name='experiment_results')
    op.drop_index('ix_experiment_results_function_name', table_name='experiment_results')
    op.drop_index('ix_experiment_results_job_id', table_name='experiment_results')
    op.drop_table('experiment_results')
    
    op.drop_index('ix_jobs_status_created', table_name='jobs')
    op.drop_index('ix_jobs_created_at', table_name='jobs')
    op.drop_index('ix_jobs_status', table_name='jobs')
    op.drop_table('jobs')
    
    # Drop the enum type
    op.execute('DROP TYPE jobstatus')
