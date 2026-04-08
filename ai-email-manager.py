#!/usr/bin/env python3
"""
AI-Powered Email Manager
Uses local Ollama models to intelligently filter spam and identify important emails
"""

import imaplib
import email
import json
import requests
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
import re

class AIEmailManager:
    def __init__(self, config_file="email_accounts.json"):
        self.config = self.load_config(config_file)
        self.ollama_url = "http://localhost:11434"
        self.ai_model = "qwen2.5-coder:7b"  # Fast model for email classification
        self.log_file = f"memory/email-log-{datetime.now().strftime('%Y-%m-%d')}.md"
        
    def load_config(self, config_file):
        """Load email accounts configuration"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create template config
            template = {
                "accounts": [
                    {
                        "name": "Account1",
                        "email": "user@example.com",
                        "password": "app_password",
                        "imap_server": "imap.gmail.com",
                        "imap_port": 993,
                        "folders": ["INBOX", "Spam"]
                    }
                ],
                "notification": {
                    "telegram_chat_id": "323785285",
                    "important_keywords": ["urgent", "importante", "fattura", "invoice", "contract"]
                }
            }
            with open(config_file, 'w') as f:
                json.dump(template, f, indent=2)
            print(f"Created template config: {config_file}")
            return template

    def query_ai(self, prompt):
        """Query local Ollama model for email analysis"""
        try:
            response = requests.post(f"{self.ollama_url}/api/generate", json={
                "model": self.ai_model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_ctx": 4096}
            }, timeout=30)
            
            if response.status_code == 200:
                return response.json()["response"].strip()
            return "ERROR"
        except Exception as e:
            self.log(f"AI query failed: {e}")
            return "ERROR"

    def analyze_email(self, subject, sender, body_preview):
        """Use AI to classify email as spam, important, or normal"""
        
        prompt = f"""Analizza questa email e classifica come:
- SPAM: Se è spam, pubblicità non richiesta, phishing
- IMPORTANT: Se contiene fatture, contratti, comunicazioni urgenti, conferme importanti
- NORMAL: Email normale, newsletter accettabili, comunicazioni standard

EMAIL:
Da: {sender}
Oggetto: {subject}
Contenuto: {body_preview[:500]}...

Rispondi SOLO con: SPAM, IMPORTANT, o NORMAL
Seguito da una breve spiegazione (max 50 caratteri)."""

        ai_response = self.query_ai(prompt)
        
        # Parse AI response
        lines = ai_response.split('\n')
        classification = lines[0].strip().upper()
        explanation = lines[1] if len(lines) > 1 else ""
        
        # Validate classification
        if classification not in ['SPAM', 'IMPORTANT', 'NORMAL']:
            # Fallback to keyword-based classification
            classification = self.fallback_classification(subject, sender, body_preview)
            explanation = "AI fallback classification"
        
        return classification, explanation

    def fallback_classification(self, subject, sender, body):
        """Fallback classification when AI fails"""
        text = (subject + " " + sender + " " + body).lower()
        
        # Spam indicators
        spam_keywords = ['viagra', 'casino', 'win money', 'click here', 'unsubscribe',
                        'limited time', 'act now', 'congratulations', 'winner']
        
        # Important indicators  
        important_keywords = ['fattura', 'invoice', 'contratto', 'contract', 'urgent',
                             'importante', 'conferma', 'confirmation', 'scadenza']
        
        for keyword in spam_keywords:
            if keyword in text:
                return 'SPAM'
                
        for keyword in important_keywords:
            if keyword in text:
                return 'IMPORTANT'
                
        return 'NORMAL'

    def connect_imap(self, account):
        """Connect to IMAP server"""
        try:
            mail = imaplib.IMAP4_SSL(account['imap_server'], account['imap_port'])
            mail.login(account['email'], account['password'])
            return mail
        except Exception as e:
            self.log(f"IMAP connection failed for {account['email']}: {e}")
            return None

    def process_emails(self, account):
        """Process emails for a single account"""
        mail = self.connect_imap(account)
        if not mail:
            return
            
        stats = {'spam_deleted': 0, 'important_found': 0, 'processed': 0}
        important_emails = []
        
        try:
            mail.select('INBOX')
            
            # Get emails from last 24 hours
            since_date = (datetime.now() - timedelta(days=1)).strftime("%d-%b-%Y")
            result, messages = mail.search(None, f'SINCE "{since_date}"')
            
            if result == 'OK':
                email_ids = messages[0].split()
                
                for email_id in email_ids[-50:]:  # Process last 50 emails
                    result, msg_data = mail.fetch(email_id, '(RFC822)')
                    
                    if result == 'OK':
                        email_message = email.message_from_bytes(msg_data[0][1])
                        
                        subject = email_message.get('subject', '')
                        sender = email_message.get('from', '')
                        
                        # Get body preview
                        body = self.get_email_body(email_message)
                        
                        # AI classification
                        classification, explanation = self.analyze_email(subject, sender, body)
                        
                        stats['processed'] += 1
                        
                        if classification == 'SPAM':
                            # Move to spam or delete
                            mail.store(email_id, '+FLAGS', '\\Deleted')
                            stats['spam_deleted'] += 1
                            self.log(f"SPAM deleted: {subject[:50]} from {sender}")
                            
                        elif classification == 'IMPORTANT':
                            important_emails.append({
                                'subject': subject,
                                'sender': sender,
                                'explanation': explanation,
                                'account': account['email']
                            })
                            stats['important_found'] += 1
                            
            # Expunge deleted emails
            mail.expunge()
                            
        except Exception as e:
            self.log(f"Error processing emails for {account['email']}: {e}")
        finally:
            mail.logout()
            
        return stats, important_emails

    def get_email_body(self, email_message):
        """Extract email body text"""
        body = ""
        try:
            if email_message.is_multipart():
                for part in email_message.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
            else:
                body = email_message.get_payload(decode=True).decode('utf-8', errors='ignore')
        except:
            body = "Could not decode body"
        
        return body[:1000]  # First 1000 chars

    def send_notification(self, important_emails, stats):
        """Send notification about important emails and stats"""
        if not important_emails and sum(stats.values()) == 0:
            return
            
        message = f"📧 **Email Scan Report - {datetime.now().strftime('%H:%M')}**\n\n"
        
        # Stats
        total_stats = {'spam_deleted': 0, 'important_found': 0, 'processed': 0}
        for account_stats in stats:
            for key, value in account_stats.items():
                total_stats[key] += value
                
        message += f"📊 **Statistics:**\n"
        message += f"• Processed: {total_stats['processed']} emails\n"
        message += f"• Spam deleted: {total_stats['spam_deleted']}\n"
        message += f"• Important found: {total_stats['important_found']}\n\n"
        
        # Important emails
        if important_emails:
            message += f"🚨 **Important Emails:**\n"
            for email_info in important_emails[:5]:  # Top 5 important
                message += f"• **{email_info['subject'][:50]}**\n"
                message += f"  From: {email_info['sender']}\n"
                message += f"  Account: {email_info['account']}\n"
                message += f"  Reason: {email_info['explanation']}\n\n"
                
        # Send to OpenClaw (will route to Telegram)
        self.log(f"NOTIFICATION: {message}")
        print(message)

    def log(self, message):
        """Log message to daily file"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry)

    def run_scan(self):
        """Main scan process"""
        self.log("=== AI Email Scan Started ===")
        
        all_stats = []
        all_important = []
        
        for account in self.config['accounts']:
            self.log(f"Processing account: {account['email']}")
            stats, important = self.process_emails(account)
            
            if stats:
                all_stats.append(stats)
                all_important.extend(important)
        
        # Send notification
        self.send_notification(all_important, all_stats)
        
        self.log("=== AI Email Scan Completed ===")

def main():
    manager = AIEmailManager()
    manager.run_scan()

if __name__ == "__main__":
    main()