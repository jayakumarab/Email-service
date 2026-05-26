from datetime import datetime

def generate_ics(event_name: str, description: str, location: str, start_dt: datetime, end_dt: datetime) -> bytes:
    """
    Generates a standard iCalendar (.ics) file content as bytes.
    Expects naive datetime objects representing UTC time.
    """
    fmt = "%Y%m%dT%H%M%SZ"
    
    start_str = start_dt.strftime(fmt)
    end_str = end_dt.strftime(fmt)
    stamp_str = datetime.utcnow().strftime(fmt)
    
    # Very basic UID generation
    uid = f"{stamp_str}-{hash(event_name)}@syncrivo.ai"
    
    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//SyncRivo//Email Service//EN
CALSCALE:GREGORIAN
METHOD:PUBLISH
BEGIN:VEVENT
DTSTART:{start_str}
DTEND:{end_str}
DTSTAMP:{stamp_str}
UID:{uid}
CREATED:{stamp_str}
DESCRIPTION:{description}
LAST-MODIFIED:{stamp_str}
LOCATION:{location}
SEQUENCE:0
STATUS:CONFIRMED
SUMMARY:{event_name}
TRANSP:OPAQUE
END:VEVENT
END:VCALENDAR
"""
    return ics_content.encode('utf-8')
