---
id: KB-ITS-001
title: Passwords and Multi-Factor Authentication
directory: IT and Security
summary: The Nimbus Peak password standard, how to reset a forgotten password, and how to set up and use multi-factor authentication.
tags: [password, MFA, multi-factor authentication, reset, authenticator, account lockout]
owner: IT Security
last_updated: 2026-10-08
---
# Passwords and Multi-Factor Authentication

Your account is the key to company systems and data. A strong password combined with multi-factor authentication (MFA) is the best protection against attackers. This article explains the rules and how to fix common problems.

## The password standard

Your Nimbus Peak password must:

- Be at least **14 characters** long
- Not contain your name, username or the word "Nimbus" or "Peak"
- Not be one of your last **10** passwords
- Not appear on lists of known breached passwords (the system checks this automatically)

You do **not** need to use a complicated mix of symbols. Length matters most. We recommend a **passphrase** of four or more random words, such as "copper lantern river biscuit". It is long, strong and easy to remember.

## When you need to change your password

Passwords **expire every 12 months**. You will receive reminders 14, 7 and 1 days before expiry. You must also change your password immediately if:

- You think someone else knows it
- You entered it on a suspicious website or in reply to a phishing email (see KB-ITS-002)
- IT Security asks you to

## Password rules

- **Never share your password** with anyone, including your manager, colleagues or IT. IT will never ask for your password.
- Do not write your password on paper or store it in a plain document.
- Do not use your Nimbus Peak password for any personal account or website.
- Use the company-approved **password manager** to store other work passwords. It is available in the Software Center and Self Service app.

## Forgotten password or locked account

Your account locks for **15 minutes** after **10 failed sign-in attempts**.

To reset a forgotten password:

1. On the sign-in page, click **Forgot password?**
2. Enter your work email address.
3. Verify your identity with your MFA method.
4. Choose a new password that meets the standard.

If you cannot use self-service reset, for example because you have lost your phone, call the **IT Service Desk at extension 4357**. You will be asked to verify your identity through a video call where you show your employee badge, or by a call-back to your manager.

## Multi-factor authentication (MFA)

MFA adds a second check when you sign in: something you **know** (your password) plus something you **have** (your phone or a security key). Even if an attacker steals your password, they cannot get in without the second factor.

MFA is **required** for all employees on all company applications, including email, the People Portal, VPN and the expense system.

### Approved MFA methods

1. **Authenticator app** with number matching (recommended): you type the number shown on your screen into the app on your phone.
2. **Hardware security key:** a small USB or NFC key. Required for IT administrators and finance roles that approve payments. Request one in the IT Self-Service Portal.
3. **Text message codes:** allowed only as a backup method because they are less secure.

### Setting up MFA

New employees set up MFA during their first-day IT session (see KB-ONB-004). To add or change a method later:

1. Go to the **My Account** page in the IT Self-Service Portal.
2. Choose **Security Info > Add method**.
3. Follow the steps to scan the QR code with the authenticator app.

We recommend setting up **two methods** so you are not locked out if you lose one.

### New phone

Before you change phones, add the authenticator app to your new phone using **Security Info**, then remove the old phone. If you have already lost access to the old phone, contact the IT Service Desk.

## MFA fatigue attacks

Attackers who have stolen a password sometimes send many MFA requests hoping you will approve one by mistake. **Never approve a sign-in request you did not start.** If you receive unexpected MFA requests:

1. Deny the request.
2. Change your password immediately.
3. Report it to the IT Service Desk as a security incident.

Because we use number matching, you cannot approve a request without seeing the number on the sign-in screen, which helps prevent this kind of attack.

## Shared and service accounts

Shared accounts are not allowed for people. Service accounts used by systems are managed by IT and must have an owner and a password stored in the privileged access vault.

## Questions

Contact the IT Service Desk at extension 4357 or itservice@nimbuspeak.example.
