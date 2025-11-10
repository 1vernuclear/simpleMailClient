import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from getpass import getpass
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

class MailClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Python Mail Client")
        
        # Email and Password (hidden)
        tk.Label(root, text="Email Address:").grid(row=0, column=0, padx=10, pady=5)
        self.email_entry = tk.Entry(root, width=50)
        self.email_entry.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(root, text="Password:").grid(row=1, column=0, padx=10, pady=5)
        self.password_entry = tk.Entry(root, show="*", width=50)
        self.password_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # Send Email Section
        tk.Label(root, text="Recipient:").grid(row=2, column=0, padx=10, pady=5)
        self.recipient_entry = tk.Entry(root, width=50)
        self.recipient_entry.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(root, text="Subject:").grid(row=3, column=0, padx=10, pady=5)
        self.subject_entry = tk.Entry(root, width=50)
        self.subject_entry.grid(row=3, column=1, padx=10, pady=5)
        
        tk.Label(root, text="Body:").grid(row=4, column=0, padx=10, pady=5)
        self.body_text = scrolledtext.ScrolledText(root, width=50, height=10)
        self.body_text.grid(row=4, column=1, padx=10, pady=5)
        
        tk.Label(root, text="Attachment:").grid(row=5, column=0, padx=10, pady=5)
        self.attachment_path = tk.StringVar()
        tk.Entry(root, textvariable=self.attachment_path, width=40, state='readonly').grid(row=5, column=1, padx=10, pady=5)
        tk.Button(root, text="Browse", command=self.browse_attachment).grid(row=5, column=2, padx=10, pady=5)
        
        tk.Button(root, text="Send Email", command=self.send_email).grid(row=6, column=1, pady=10)
        
        # Receive Emails Section
        tk.Label(root, text="Number of Emails to Fetch:").grid(row=7, column=0, padx=10, pady=5)
        self.num_emails_entry = tk.Entry(root, width=50)
        self.num_emails_entry.insert(0, "5")
        self.num_emails_entry.grid(row=7, column=1, padx=10, pady=5)
        
        tk.Button(root, text="Receive Emails", command=self.receive_emails).grid(row=8, column=1, pady=10)
        
        # Output Area
        self.output_text = scrolledtext.ScrolledText(root, width=60, height=15)
        self.output_text.grid(row=9, column=0, columnspan=3, padx=10, pady=10)

    def browse_attachment(self):
        file_path = filedialog.askopenfilename(title="Select Attachment")
        if file_path:
            self.attachment_path.set(file_path)

    def send_email(self):
        sender_email = self.email_entry.get()
        sender_password = self.password_entry.get()
        recipient_email = self.recipient_entry.get()
        subject = self.subject_entry.get()
        body = self.body_text.get("1.0", tk.END).strip()
        attachment = self.attachment_path.get()

        if not all([sender_email, sender_password, recipient_email, subject, body]):
            messagebox.showerror("Error", "Please fill all fields.")
            return

        # Create the email message
        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg.attach(MIMEText(body, 'plain'))

        # Add attachment if selected
        if attachment:
            try:
                part = MIMEBase('application', 'octet-stream')
                with open(attachment, 'rb') as f:
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f"attachment; filename={attachment.split('/')[-1]}")
                msg.attach(part)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to attach file: {e}")
                return

        try:
            # Connect to SMTP server (Gmail example)
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, recipient_email, msg.as_string())
            self.output_text.insert(tk.END, "Email sent successfully!\n")
        except Exception as e:
            messagebox.showerror("Error", f"Error sending email: {e}")

    def receive_emails(self):
        email_address = self.email_entry.get()
        password = self.password_entry.get()
        try:
            num = int(self.num_emails_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid number of emails.")
            return

        self.output_text.delete("1.0", tk.END)  # Clear output

        try:
            # Connect to IMAP server (Gmail example)
            mail = imaplib.IMAP4_SSL('imap.gmail.com')
            mail.login(email_address, password)
            mail.select('inbox')
            
            # Search for recent emails
            status, messages = mail.search(None, 'ALL')
            email_ids = messages[0].split()[-num:]  # Get last N emails
            
            for email_id in email_ids:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                msg = email.message_from_bytes(msg_data[0][1])
                
                self.output_text.insert(tk.END, f"From: {msg['From']}\n")
                self.output_text.insert(tk.END, f"Subject: {msg['Subject']}\n")
                self.output_text.insert(tk.END, f"Date: {msg['Date']}\n")
                
                # Extract body
                body = ""
                if msg.is_multipart():
                    for part in msg.get_payload():
                        if part.get_content_type() == 'text/plain':
                            body = part.get_payload(decode=True).decode()
                            break
                        elif part.get_content_maintype() == 'multipart':
                            continue
                        elif part.get('Content-Disposition') is not None:
                            # Handle attachment
                            filename = part.get_filename()
                            if filename:
                                save_path = filedialog.asksaveasfilename(defaultextension=".dat", initialfile=filename)
                                if save_path:
                                    with open(save_path, 'wb') as f:
                                        f.write(part.get_payload(decode=True))
                                    self.output_text.insert(tk.END, f"Attachment saved: {filename}\n")
                else:
                    body = msg.get_payload(decode=True).decode()
                
                self.output_text.insert(tk.END, f"Body: {body}\n")
                self.output_text.insert(tk.END, "\n---\n")
            
            mail.logout()
        except Exception as e:
            messagebox.showerror("Error", f"Error receiving emails: {e}")

# Run the GUI
if __name__ == "__main__":
    root = tk.Tk()
    app = MailClientGUI(root)
    root.mainloop()