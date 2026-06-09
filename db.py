import os
import pandas as pd

# Global variables that app.py looks for
KB_FOLDER = 'mock_data/existing_kb'
TICKETS_CSV_PATH = 'mock_data/tickets.csv'

def ensure_fallback_data():
    """Generates the folders and initial test files if they don't exist."""
    os.makedirs(KB_FOLDER, exist_ok=True)
    
    if not os.path.exists(TICKETS_CSV_PATH):
        data = {
            'ticket_id': [101, 102, 103, 104, 105, 106, 107, 108],
            'title': [
                'Bluetooth headphones not connecting', 'Cannot pair bluetooth mouse', 'Wireless headset connection drops',
                'Office printer offline', 'Printer jamming on tray 2', 'Cannot connect to HP deskjet printer',
                'Forgot my portal password', 'Password reset link expired'
            ],
            'description': [
                'My JBL headphones refuse to connect via Bluetooth after updating OS.',
                'The Logitech mouse will not enter pairing mode or show up in bluetooth settings.',
                'Audio drops completely every 5 minutes while connected over bluetooth.',
                'The main Xerox printer on the 2nd floor displays offline and wont accept print jobs.',
                'Paper constantly jams in tray 2 when trying to print double-sided documents.',
                'Network printer is not discoverable from my local machine.',
                'I am locked out of my corporate portal account and need a recovery link.',
                'Clicked the password recovery link but it says expired.'
            ]
        }
        pd.DataFrame(data).to_csv(TICKETS_CSV_PATH, index=False)
    
    if not os.listdir(KB_FOLDER):
        with open(os.path.join(KB_FOLDER, 'password_reset.md'), 'w', encoding='utf-8') as f:
            f.write("# How to Reset Your Corporate Password\nSteps to reset portal account passwords and clear links.")