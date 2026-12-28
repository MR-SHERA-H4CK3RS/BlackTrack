# BlackTrack

BlackTrack is an educational Termux toolkit with:
1. Public IP geolocation lookup.
2. A consent-based browser diagnostics page served locally on port `8080` and optionally exposed through ngrok.

## Features

- Neon-green terminal banner and menu.
- IPv4/IPv6 public IP lookup.
- Approximate ISP/network location details.
- Flask diagnostics server.
- ngrok tunnel started automatically after the user enters their own Authtoken.
- Custom Matrix-style browser page.
- Visitor must review the notice and click the consent checkbox and button before diagnostic data is sent.

## Installation (Termux)

```bash
pkg update && pkg upgrade -y
pkg install python git -y
git clone https://github.com/MR-SHERA-H4CK3RS/BlackTrack.git
cd BlackTrack
pip install -r requirements.txt
python main.py
```

If you downloaded the ZIP instead, extract it, enter the `BlackTrack` folder, then run:

```bash
pip install -r requirements.txt
python main.py
```

## ngrok setup

Create an ngrok account and copy your Authtoken from the ngrok dashboard. Choose **Browser Diagnostics** in BlackTrack and paste the token when prompted. The token input is hidden. BlackTrack starts Flask on `127.0.0.1:8080` and asks ngrok to create an HTTPS tunnel.

Do not share your Authtoken. Do not commit it to GitHub. Use a trusted personal device and stop the server when finished.

## Diagnostics collected

Only after the visitor actively accepts the notice and clicks the share button:
- Public IP address, determined from the incoming connection.
- Battery percentage, if supported by the browser.
- Screen width and height.
- Browser User-Agent string.

The browser may not support the Battery Status API, so battery percentage can be unavailable. Browser type is inferred from the User-Agent and may not be perfectly reliable.

## IP lookup limitations

IP geolocation is approximate. It generally identifies an ISP/network registration area or gateway, not a person's exact address. Results depend on the third-party lookup provider and may be incomplete.

## Responsible use

Use this software only for educational purposes, with informed consent from participants and authorization for the systems and networks involved. Do not use it for covert tracking, deception, harassment, or unauthorized collection.

## License

MIT
