from datetime import date, datetime, time, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.job import EmploymentType, Job, WorkMode
from app.schemas.job import JobCreate


# Create a new job in the database.
# The function receives validated data and the owner's ID.
def create_job(
    db: Session,
    job_data: JobCreate,
    user_id: int,
) -> Job:
    new_job = Job(
        user_id=user_id,
        title=job_data.title,
        company=job_data.company,
        location=job_data.location,
        work_mode=job_data.work_mode,
        employment_type=job_data.employment_type,
        description=job_data.description,
        salary_min=job_data.salary_min,
        salary_max=job_data.salary_max,
        url=job_data.url,
    )

    # Add the new job to the current database session.
    db.add(new_job)

    try:
        # Save the changes permanently in the database.
        db.commit()

    except IntegrityError:
        # Roll back the failed transaction.
        db.rollback()

        # Pass the database error to the API layer.
        raise

    # Refresh the object to load database-generated values.
    db.refresh(new_job)

    return new_job


# Retrieve jobs belonging to a specific user with pagination.
# The newest jobs will appear first.
def get_jobs(
    db: Session,
    user_id: int,
    sort_by: str = "created_at",
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    company: str | None = None,
    employment_type: EmploymentType | None = None,
    location: str | None = None,
    work_mode: WorkMode | None = None,
    min_salary: int | None = None,
    max_salary: int | None = None,
    created_after: date | None = None,
    created_before: date | None = None,
) -> list[Job]:

    statement = select(Job).where(Job.user_id == user_id)

    # Filter jobs by title if search is provided.
    if search:
        statement = statement.where(
            Job.title.ilike(f"%{search}%")
        )

    # Filter jobs by company if provided.
    if company:
        statement = statement.where(
            Job.company.ilike(f"%{company}%")
        )

    # Filter jobs by location if provided.
    if location:
        statement = statement.where(
            Job.location.ilike(f"%{location}%")
        )

    # Filter jobs by work mode.
    if work_mode is not None:
        statement = statement.where(
            Job.work_mode == work_mode
        )

    # Filter jobs by employment type.
    if employment_type is not None:
        statement = statement.where(
            Job.employment_type == employment_type
        )

    # Filter jobs by minimum desired salary.
    if min_salary is not None:
        statement = statement.where(
            Job.salary_max >= min_salary
        )

    # Filter jobs by maximum desired salary.
    if max_salary is not None:
        statement = statement.where(
            Job.salary_min <= max_salary
        )

    # Filter jobs published on or after the selected date.
    if created_after is not None:
        start_date = datetime.combine(
            created_after,
            time.min,
            tzinfo=timezone.utc,
        )
        statement = statement.where(
            Job.created_at >= start_date
        )

    # Filter jobs published on or before the selected date.
    if created_before is not None:
        end_date = datetime.combine(
            created_before + timedelta(days=1),
            time.min,
            tzinfo=timezone.utc,
        )
        statement = statement.where(
            Job.created_at < end_date
        )

    # Sort jobs based on the selected option.
    if sort_by == "salary_desc":
        statement = statement.order_by(
            Job.salary_max.desc().nulls_last()
        )

    elif sort_by == "salary_asc":
        statement = statement.order_by(
            Job.salary_min.asc().nulls_last()
        )

    else:
        statement = statement.order_by(
            Job.created_at.desc()
        )

    # Apply pagination.
    statement = (
        statement
        .offset(skip)
        .limit(limit)
    )

    result = db.execute(statement)

    return list(result.scalars().all())


# Retrieve a job belonging to a specific user.
# Return None if the job does not exist or belongs to another user.
def get_job_by_id(
    db: Session,
    job_id: int,
    user_id: int,
) -> Job | None:

    statement = select(Job).where(
        Job.id == job_id,
        Job.user_id == user_id,
    )

    result = db.execute(statement)

    return result.scalar_one_or_none()


# Update an existing job in the database.
# The function replaces the job data with the new validated data.
def update_job(
    db: Session,
    job: Job,
    job_data: JobCreate,
) -> Job:

    # Update the job fields with the new values.
    job.title = job_data.title
    job.company = job_data.company
    job.location = job_data.location
    job.work_mode = job_data.work_mode
    job.employment_type = job_data.employment_type
    job.description = job_data.description
    job.salary_min = job_data.salary_min
    job.salary_max = job_data.salary_max
    job.url = job_data.url

    try:
        # Save the changes permanently in the database.
        db.commit()

    except IntegrityError:
        # Roll back the failed transaction.
        db.rollback()

        # Pass the database error to the API layer.
        raise

    # Refresh the object to get the latest database values.
    db.refresh(job)

    return job


# Delete a job from the database.
# Return True if the job was found and deleted.
def delete_job(db: Session, job: Job) -> bool:
    db.delete(job)
    db.commit()

    return True
