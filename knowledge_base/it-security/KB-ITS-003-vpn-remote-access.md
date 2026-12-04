---
id: KB-ITS-003
title: PeakConnect VPN and Remote Access
directory: IT and Security
summary: When and how to use the PeakConnect VPN, connecting from home, hotels and public Wi-Fi, and troubleshooting common connection problems.
tags: [VPN, PeakConnect, remote access, Wi-Fi, network, troubleshooting]
owner: IT Infrastructure
last_updated: 2026-09-18
---
# PeakConnect VPN and Remote Access

PeakConnect is the Nimbus Peak virtual private network (VPN). It creates an encrypted connection between your laptop and the company network, so you can use internal systems securely from anywhere. This article explains when to use it and how to fix common problems.

## When you need the VPN

Many cloud applications, such as email, chat, video meetings and the People Portal, work over the internet without the VPN, protected by MFA. You **need PeakConnect** when you:

- Access **internal systems**, such as file shares, the finance system, engineering tools, internal reporting dashboards and some legacy applications
- Work from **public or untrusted networks**, such as hotels, airports, cafes or conference venues. In these places, connect to PeakConnect even if you only use cloud apps.
- Are asked to by IT Security during an incident

PeakConnect is set to **connect automatically** when your laptop detects that it is outside a company office. You will see a green shield icon in the system tray (Windows) or menu bar (macOS) when you are connected.

## Connecting manually

1. Click the **PeakConnect** icon.
2. Select **Connect**. The default gateway is chosen automatically based on your location.
3. Approve the MFA request on your phone (see KB-ITS-001).
4. Wait for the icon to turn green.

The VPN disconnects automatically after **12 hours** or if your laptop is idle for more than **2 hours**. Reconnect when needed.

## Working from home

- Use your home Wi-Fi, which should be protected with a strong password and WPA2 or WPA3 security.
- Change the default administrator password on your home router.
- Keep your router's software up to date.
- Avoid connecting your work laptop to shared or open networks in apartment buildings.

A wired connection is more reliable for video calls if your Wi-Fi is weak.

## Hotels, airports and public Wi-Fi

- Always connect to PeakConnect immediately after joining public Wi-Fi.
- Be careful with networks that have generic names like "Free Airport WiFi". Ask staff for the official network name.
- If a public network requires you to accept terms on a web page (a "captive portal"), connect to Wi-Fi, accept the terms in your browser, then connect PeakConnect.
- If public Wi-Fi is unreliable, use your company phone's hotspot (or your personal phone's hotspot) instead.

## Traveling abroad

PeakConnect works in most countries. Some countries restrict VPN use, and in a few countries company laptops must not be taken at all. Check the **Travel Security Guide** in the IT Self-Service Portal at least two weeks before international travel, and contact IT Security if you are traveling to a high-risk country. Working from another country also requires approval under the Hybrid and Remote Work Policy (KB-HRP-003). Travel booking rules are in KB-TRV-001.

## Troubleshooting

| Problem | What to try |
|---|---|
| PeakConnect will not connect | Check that you have internet access by opening a public website. Restart PeakConnect. Restart your laptop. |
| "Authentication failed" | Your password may have expired. Sign in to the IT Self-Service Portal to check, and make sure you approved the MFA request. |
| Connected but cannot reach a system | Disconnect and reconnect. Check whether the system is listed as down on the IT Status Page. Confirm you have access to that system. |
| Very slow connection | Move closer to your Wi-Fi router or use a cable. Close large downloads and streaming. Select a different gateway in PeakConnect settings. |
| Video calls drop when VPN is on | Video meetings are routed outside the VPN automatically. Make sure PeakConnect is updated to the latest version from the Software Center. |
| Captive portal page will not load | Disconnect PeakConnect, open any website to trigger the hotel login page, accept, then reconnect. |

If none of these help, contact the **IT Service Desk at extension 4357**, or use the chat in the IT Self-Service Portal from your phone. Tell them your location, the error message and what you have already tried.

## Security rules

- Do not install other VPN software or browser VPN extensions on company devices.
- Do not try to bypass or disable PeakConnect.
- Do not connect personal devices to PeakConnect. It is only available on company-managed devices.
- Disconnect from PeakConnect when using a company laptop for approved limited personal use, such as streaming, so that company bandwidth is not used.

## Questions

Contact the IT Service Desk at extension 4357 or itservice@nimbuspeak.example.
