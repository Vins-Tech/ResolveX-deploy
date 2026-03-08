import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from services.email_sender import email_sender
from services.report_generator import generate_complaint_report


def _do_not_reply_footer():
    return """
    <hr style="border: none; border-top: 1px solid #e2e8f0; margin: 24px 0;">
    <p style="color: #e53e3e; font-weight: bold; font-size: 13px; margin: 0;">
        ⚠️ Do not reply to this email.
    </p>
    <p style="color: #718096; font-size: 12px; margin: 4px 0 0 0;">
        This is an automated message sent by ResolveX. For assistance, use the support section in the app.
    </p>
    """


def _base_template(content: str) -> str:
    return f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 24px; background: #f8f9fa;">
        <div style="background: #1a1a2e; padding: 16px 24px; border-radius: 8px 8px 0 0;">
            <h2 style="color: white; margin: 0; font-size: 20px;">🚗 ResolveX</h2>
            <p style="color: #a0aec0; margin: 4px 0 0 0; font-size: 13px;">AI Dispute Resolution System</p>
        </div>
        <div style="background: white; padding: 24px; border-radius: 0 0 8px 8px; border: 1px solid #e2e8f0;">
            {content}
            {_do_not_reply_footer()}
        </div>
    </div>
    """


def notify_scheduled_call(
    user_email: str,
    officer_email: str,
    slot: str,
    complaint_summary: str,
    user_details: dict,
    ride_details: dict,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = []
):
    report_path = generate_complaint_report(
        user_details=user_details,
        ride_details=ride_details,
        complaint_summary=complaint_summary,
        severity=severity,
        policies_violated=policies_violated,
        proof_paths=proof_paths
    )

    # ── email to user ──
    user_content = f"""
    <p style="color: #333; font-size: 15px;">Hi <strong>{user_details.get('name', 'there')}</strong>,</p>
    <p style="color: #333;">Your complaint has been received and a support call has been scheduled.</p>

    <div style="background: #f8f9fa; border-left: 4px solid #1a1a2e; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>Complaint:</strong> {complaint_summary}</p>
        <p style="margin: 0;"><strong>Scheduled Time:</strong> {slot}</p>
    </div>

    <p style="color: #333;">Our support officer will call you at the scheduled time. Please keep your phone available.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX Support Team</strong></p>
    """

    email_sender.send_email(
        subject="Your Support Call is Scheduled - ResolveX",
        body=_base_template(user_content),
        to_emails=user_email,
        html=True
    )

    # ── email to officer ──
    severity_color = {
        "low": "#28a745",
        "medium": "#ffc107",
        "high": "#fd7e14",
        "urgent": "#dc3545"
    }.get(severity.lower(), "#718096")

    officer_content = f"""
    <p style="color: #333; font-size: 15px;">Hi,</p>
    <p style="color: #333;">A new complaint has been assigned to you. Please find the full complaint report attached.</p>

    <div style="background: #f8f9fa; border-left: 4px solid {severity_color}; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>Severity:</strong> 
            <span style="background: {severity_color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">
                {severity.upper()}
            </span>
        </p>
        <p style="margin: 0 0 8px 0;"><strong>Scheduled Time:</strong> {slot}</p>
        <p style="margin: 0;"><strong>User Phone:</strong> {user_details.get('phone')}</p>
    </div>

    <p style="color: #333;">Please review the report and be available at the scheduled time.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX Support Team</strong></p>
    """

    email_sender.send_email(
        subject=f"[{severity.upper()}] New Complaint Assigned - ResolveX",
        body=_base_template(officer_content),
        to_emails=officer_email,
        attachments=[report_path],
        html=True
    )
    print(f"✅ Scheduled call emails sent to {user_email} and {officer_email}")


def notify_immediate_call(
    user_email: str,
    officer_email: str,
    complaint_summary: str,
    user_details: dict,
    ride_details: dict,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = []
):
    report_path = generate_complaint_report(
        user_details=user_details,
        ride_details=ride_details,
        complaint_summary=complaint_summary,
        severity=severity,
        policies_violated=policies_violated,
        proof_paths=proof_paths
    )

    # ── email to user ──
    user_content = f"""
    <p style="color: #333; font-size: 15px;">Hi <strong>{user_details.get('name', 'there')}</strong>,</p>

    <div style="background: #fff5f5; border-left: 4px solid #dc3545; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="color: #dc3545; font-weight: bold; margin: 0 0 8px 0;">🚨 Urgent Complaint Received</p>
        <p style="margin: 0;">A support officer will call you within <strong>5 minutes</strong>.</p>
    </div>

    <div style="background: #f8f9fa; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0;"><strong>Complaint:</strong> {complaint_summary}</p>
    </div>

    <p style="color: #333;">Please keep your phone available.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX Support Team</strong></p>
    """

    email_sender.send_email(
        subject="🚨 Urgent: Support Officer Connecting Shortly - ResolveX",
        body=_base_template(user_content),
        to_emails=user_email,
        html=True
    )

    # ── email to officer ──
    officer_content = f"""
    <p style="color: #333; font-size: 15px;">Hi,</p>

    <div style="background: #fff5f5; border-left: 4px solid #dc3545; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="color: #dc3545; font-weight: bold; margin: 0 0 8px 0;">🚨 URGENT - Immediate Call Required</p>
        <p style="margin: 0 0 8px 0;"><strong>User Phone:</strong> {user_details.get('phone')}</p>
        <p style="margin: 0;"><strong>Complaint:</strong> {complaint_summary}</p>
    </div>

    <p style="color: #dc3545; font-weight: bold;">Please call the user within 5 minutes.</p>
    <p style="color: #333;">Full complaint report is attached.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX Support Team</strong></p>
    """

    email_sender.send_email(
        subject="🚨 URGENT Complaint - Immediate Call Required - ResolveX",
        body=_base_template(officer_content),
        to_emails=officer_email,
        attachments=[report_path],
        html=True
    )
    print(f"✅ Urgent call emails sent to {user_email} and {officer_email}")


def notify_manager_no_officers(
    manager_email: str,
    user_details: dict,
    ride_details: dict,
    complaint_summary: str,
    severity: str,
    policies_violated: list[str],
    proof_paths: list[str] = []
):
    report_path = generate_complaint_report(
        user_details=user_details,
        ride_details=ride_details,
        complaint_summary=complaint_summary,
        severity=severity,
        policies_violated=policies_violated,
        proof_paths=proof_paths
    )

    content = f"""
    <p style="color: #333; font-size: 15px;">Hi,</p>

    <div style="background: #fff5f5; border-left: 4px solid #dc3545; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="color: #dc3545; font-weight: bold; margin: 0 0 8px 0;">🚨 No Officers Available - Immediate Attention Required</p>
        <p style="margin: 0;">An urgent complaint has been filed but no support officers are currently available.</p>
    </div>

    <div style="background: #f8f9fa; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>User Name:</strong> {user_details.get('name')}</p>
        <p style="margin: 0 0 8px 0;"><strong>User Phone:</strong> {user_details.get('phone')}</p>
        <p style="margin: 0 0 8px 0;"><strong>Severity:</strong> {severity.upper()}</p>
        <p style="margin: 0;"><strong>Complaint:</strong> {complaint_summary}</p>
    </div>

    <p style="color: #dc3545; font-weight: bold;">Please assign an officer or handle this personally.</p>
    <p style="color: #333;">Full complaint report is attached.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX System</strong></p>
    """

    email_sender.send_email(
        subject="🚨 URGENT - No Officers Available - ResolveX",
        body=_base_template(content),
        to_emails=manager_email,
        attachments=[report_path],
        html=True
    )
    print(f"✅ Manager alert sent to {manager_email}")


def notify_driver_warning(
    driver_email: str,
    driver_name: str,
    complaint_summary: str,
    policies_violated: list[str],
    warning_count: int
):
    content = f"""
    <p style="color: #333; font-size: 15px;">Hi <strong>{driver_name}</strong>,</p>
    <p style="color: #333;">We have received a complaint regarding your recent trip on our platform. After review, we have found that your conduct violated our platform policies.</p>

    <div style="background: #fff8e1; border-left: 4px solid #ffc107; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>Complaint:</strong> {complaint_summary}</p>
        <p style="margin: 0;"><strong>Policies Violated:</strong></p>
        <ul style="margin: 8px 0 0 0; padding-left: 20px;">
            {''.join(f'<li style="color: #333;">{p}</li>' for p in policies_violated) if policies_violated else '<li>General conduct policy</li>'}
        </ul>
    </div>

    <div style="background: #f8f9fa; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0;"><strong>Total Warnings on Account:</strong> 
            <span style="background: #ffc107; color: #333; padding: 2px 8px; border-radius: 4px;">
                {warning_count}
            </span>
        </p>
    </div>

    <p style="color: #333;">Please ensure you follow our platform policies going forward. Repeated violations may result in suspension of your account.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX Support Team</strong></p>
    """

    email_sender.send_email(
        subject="Warning Notice - ResolveX",
        body=_base_template(content),
        to_emails=driver_email,
        html=True
    )
    print(f"✅ Warning email sent to driver {driver_name}")


def notify_manager_driver_warnings(
    manager_email: str,
    driver_name: str,
    driver_email: str,
    driver_phone: str,
    complaint_summary: str,
    policies_violated: list[str],
    warning_count: int
):
    content = f"""
    <p style="color: #333; font-size: 15px;">Hi,</p>
    <p style="color: #333;">A driver on your platform has exceeded the warning limit and requires your attention.</p>

    <div style="background: #f8f9fa; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>Driver Name:</strong> {driver_name}</p>
        <p style="margin: 0 0 8px 0;"><strong>Driver Email:</strong> {driver_email}</p>
        <p style="margin: 0 0 8px 0;"><strong>Driver Phone:</strong> {driver_phone}</p>
        <p style="margin: 0;"><strong>Total Warnings:</strong>
            <span style="background: #dc3545; color: white; padding: 2px 8px; border-radius: 4px;">
                {warning_count}
            </span>
        </p>
    </div>

    <div style="background: #fff5f5; border-left: 4px solid #dc3545; padding: 12px 16px; margin: 16px 0; border-radius: 4px;">
        <p style="margin: 0 0 8px 0;"><strong>Latest Complaint:</strong> {complaint_summary}</p>
        <p style="margin: 0;"><strong>Policies Violated:</strong></p>
        <ul style="margin: 8px 0 0 0; padding-left: 20px;">
            {''.join(f'<li style="color: #333;">{p}</li>' for p in policies_violated) if policies_violated else '<li>General conduct policy</li>'}
        </ul>
    </div>

    <p style="color: #dc3545; font-weight: bold;">Please review this driver's account and take appropriate action.</p>
    <p style="color: #333;">Thank you,<br><strong>ResolveX System</strong></p>
    """

    email_sender.send_email(
        subject=f"Driver Warning Limit Exceeded - {driver_name} - ResolveX",
        body=_base_template(content),
        to_emails=manager_email,
        html=True
    )
    print(f"✅ Manager alerted about driver {driver_name}")