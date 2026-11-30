from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from typing import Literal

from app.core.database import get_db
from app.schemas.job import JobCreate, JobResponse
from app.services import job_service
from app.core.security import get_current_user
from app.models.user import User
from app.models.job import WorkMode, EmploymentType

# Create a router for all job-related API endpoints.
router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


# Create a new job.

@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return job_service.create_job(
            db,
            job_data,
            user_id=current_user.id,
        )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A job with this URL already exists",
        )


# Retrieve jobs belonging to the current user with pagination.
@router.get("/", response_model=list[JobResponse])
def read_jobs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    company: str | None = Query(default=None),
    location: str | None = Query(default=None),
    work_mode: WorkMode | None = Query(default=None),
    employment_type: EmploymentType | None = Query(default=None),
    min_salary: int | None = Query(default=None, ge=0),
    max_salary: int | None = Query(default=None, ge=0),
    created_after: date | None = Query(default=None),
    created_before: date | None = Query(default=None),
    sort_by: Literal["created_at", "salary_desc", "salary_asc"] = Query(
        default="created_at"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate the date range
    if (
        created_after is not None
        and created_before is not None
        and created_after > created_before
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="created_after must be before or equal to created_before",
        )

    return job_service.get_jobs(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        search=search,
        company=company,
        location=location,
        work_mode=work_mode,
        employment_type=employment_type,
        min_salary=min_salary,
        max_salary=max_salary,
        created_after=created_after,
        created_before=created_before,
        sort_by=sort_by,
    )


# Retrieve one job belonging to the current user.
@router.get("/{job_id}", response_model=JobResponse)
def read_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = job_service.get_job_by_id(
        db,
        job_id,
        user_id=current_user.id,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    return job


# Update an existing job by its ID.
@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Find the job in the database.
    job = job_service.get_job_by_id(
        db,
        job_id,
        user_id=current_user.id,
    )

    # Return an error if the job does not exist.
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    try:
        # Update the job with the new data.
        return job_service.update_job(db, job, job_data)

    except IntegrityError:
        # Return a conflict error if the job URL already exists.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A job with this URL already exists",
        )


# Delete a job by its ID.
@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = job_service.get_job_by_id(
        db,
        job_id,
        user_id=current_user.id,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    job_service.delete_job(db, job)
