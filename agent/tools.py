import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from langchain_core.tools import tool
from db.queries import (
    get_ride_by_id,
    get_user_by_id,
    get_driver_by_id,
    get_available_officer,
    get_next_available_slot,
    book_call,
    add_driver_warning
)
from rag.retriever import retrieve_policies, retrieve_faqs
from services.email_templates import (
    notify_immediate_call,
    notify_scheduled_call,
    notify_manager_no_officers,
    notify_driver_warning,
    notify_manager_driver_warnings
)

import logging
logger = logging.getLogger("ResolveX")

WARNING_LIMIT = 3


@tool
def verify_ride(ride_id: str, user_id: str) -> dict:
    """
    Verify if a ride exists and belongs to the user.
    Returns COMPLETE ride details including driver info, timings, distances and amounts.
    Always pass the returned ride dict directly to other tools — never modify it.
    """
    ride = get_ride_by_id(ride_id, user_id)
    if not ride:
        result = {"verified": False, "message": "Ride not found or doesn't belong to this user."}
    else:
        result = {"verified": True, "ride": ride}
    logger.info(f"verify_ride | ride_id={ride_id} | user_id={user_id} | verified={result['verified']}")
    return result


@tool
def fetch_policies(complaint_text: str) -> list[str]:
    """
    Fetch relevant company policies based on the complaint text using RAG.
    Always call this before analyzing the complaint.
    """
    result = retrieve_policies(complaint_text)
    logger.info(f"fetch_policies | complaint='{complaint_text[:100]}' | {len(result)} policies retrieved")
    return result


@tool
def fetch_faqs(query: str) -> list[str]:
    """
    Search FAQ knowledge base to answer user questions.
    Use this when user asks general questions like:
    - How do I get a refund?
    - What payment methods are accepted?
    - What should I do if driver is drunk?
    - How long does refund take?
    Do NOT use this for complaint analysis — use fetch_policies for that.
    """
    result = retrieve_faqs(query)
    logger.info(f"fetch_faqs | query='{query[:100]}' | {len(result)} FAQs retrieved")
    return result


@tool
def arrange_immediate_call(
    user_id: str,
    complaint_summary: str,
    ride_details: dict,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = []
) -> dict:
    """
    Arrange an immediate call for URGENT complaints (safety, assault, accident, drunk driving).
    Pass the COMPLETE ride dict from verify_ride — do not construct manually.
    If officer available → books call + sends emails with PDF report.
    If no officer → alerts manager + notifies user.
    """
    logger.info(f"arrange_immediate_call | user_id={user_id} | severity={severity}")

    user    = get_user_by_id(user_id)
    officer = get_available_officer()

    user["email"] = os.getenv("USER_EMAIL")

    if officer:
        officer["email"] = os.getenv("OFFICER_EMAIL")
        slot = get_next_available_slot()
        book_call(user_id, officer["id"], slot, "immediate")
        notify_immediate_call(
            user_email=os.getenv("USER_EMAIL"),
            officer_email=os.getenv("OFFICER_EMAIL"),
            complaint_summary=complaint_summary,
            user_details=user,
            ride_details=ride_details,
            severity=severity,
            policies_violated=policies_violated,
            proof_paths=proof_paths
        )
        logger.info(f"IMMEDIATE CALL BOOKED | slot={slot}")
        return {"success": True, "message": "Immediate call arranged successfully.", "slot": slot}
    else:
        notify_manager_no_officers(
            manager_email=os.getenv("MANAGER_EMAIL"),
            user_details=user,
            ride_details=ride_details,
            complaint_summary=complaint_summary,
            severity=severity,
            policies_violated=policies_violated,
            proof_paths=proof_paths
        )
        logger.warning(f"NO OFFICERS AVAILABLE | user_id={user_id} | manager alerted")
        return {"success": False, "message": "No officers available. Manager has been alerted."}


@tool
def schedule_call(
    user_id: str,
    complaint_summary: str,
    ride_details: dict,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = []
) -> dict:
    """
    Schedule a support call for non-urgent complaints requiring human involvement.
    Pass the COMPLETE ride dict from verify_ride — do not construct manually.
    Books next available slot + sends emails with PDF report to user and officer.
    """
    logger.info(f"schedule_call | user_id={user_id} | severity={severity}")

    user    = get_user_by_id(user_id)
    officer = get_available_officer()
    slot    = get_next_available_slot()

    user["email"] = os.getenv("USER_EMAIL")

    if officer:
        officer["email"] = os.getenv("OFFICER_EMAIL")
        book_call(user_id, officer["id"], slot, "scheduled")
        notify_scheduled_call(
            user_email=os.getenv("USER_EMAIL"),
            officer_email=os.getenv("OFFICER_EMAIL"),
            slot=slot,
            complaint_summary=complaint_summary,
            user_details=user,
            ride_details=ride_details,
            severity=severity,
            policies_violated=policies_violated,
            proof_paths=proof_paths
        )
        logger.info(f"SCHEDULED CALL BOOKED | slot={slot}")
        return {"success": True, "message": "Call scheduled successfully.", "slot": slot}
    else:
        notify_manager_no_officers(
            manager_email=os.getenv("MANAGER_EMAIL"),
            user_details=user,
            ride_details=ride_details,
            complaint_summary=complaint_summary,
            severity=severity,
            policies_violated=policies_violated,
            proof_paths=proof_paths
        )
        logger.warning(f"NO OFFICERS AVAILABLE | user_id={user_id} | manager alerted")
        return {"success": False, "message": "No officers available. Manager has been alerted."}


@tool
def warn_driver(
    driver_id: str,
    complaint_summary: str,
    policies_violated: list[str]
) -> dict:
    """
    Issue a warning to a driver found at fault.
    Increments warning count in DB.
    If warnings exceed limit → alerts manager.
    Always call this when driver is clearly at fault.
    """
    logger.info(f"warn_driver | driver_id={driver_id}")

    driver = get_driver_by_id(driver_id)
    if not driver:
        return {"success": False, "message": "Driver not found."}

    driver["email"] = os.getenv("DRIVER_EMAIL")
    warning_count   = add_driver_warning(driver_id)

    notify_driver_warning(
        driver_email=os.getenv("DRIVER_EMAIL"),
        driver_name=driver["name"],
        complaint_summary=complaint_summary,
        policies_violated=policies_violated,
        warning_count=warning_count
    )

    if warning_count > WARNING_LIMIT:
        notify_manager_driver_warnings(
            manager_email=os.getenv("MANAGER_EMAIL"),
            driver_name=driver["name"],
            driver_email=os.getenv("DRIVER_EMAIL"),
            driver_phone=driver["phone"],
            complaint_summary=complaint_summary,
            policies_violated=policies_violated,
            warning_count=warning_count
        )
        logger.warning(f"DRIVER WARNING LIMIT EXCEEDED | driver={driver['name']} | warnings={warning_count}")

    logger.info(f"DRIVER WARNED | driver={driver['name']} | warnings={warning_count}")
    return {"success": True, "message": "Driver warning issued successfully."}


@tool
def end_conversation(closing_message: str) -> dict:
    """
    Call this tool to end the conversation after:
    - complaint has been resolved
    - low severity complaint explained and closed
    - user says bye/thanks and no pending issues
    Always provide a warm closing message.
    """
    logger.info(f"end_conversation | message='{closing_message}'")
    return {"end": True, "message": closing_message}