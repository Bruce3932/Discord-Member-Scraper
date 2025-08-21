# Discord Member Scraper

This is a powerful and easy-to-use application designed to extract a list of members from one or more Discord servers. It features a simple graphical user interface (GUI) and is optimized for use with reliable, paid proxy services to ensure consistent performance.

-----

## Features

  * **GUI Interface:** A user-friendly window with fields for all necessary inputs.
  * **Multiple Guild Support:** Scrape members from several servers at once by entering a comma-separated list of Guild IDs.
  * **Proxy Integration:** Use paid proxies to prevent rate limiting and connection issues. The application supports a comma-separated list of proxies for added flexibility.
  * **Persistent Data:** The app automatically saves your bot tokens, guild IDs, and proxy lists for future use.
  * **Real-time Logging:** A built-in log window provides live feedback on the scraping process, including which members are being fetched and any connection errors.
  * **CSV Export:** All extracted member data is automatically saved to a `members_[guild_id].csv` file in the `output` folder.

-----

## How to Use

### 2\. Getting Started

1.  **Create a Discord Bot:** Go to the [Discord Developer Portal](https://discord.com/developers/applications) and create a new application.
2.  **Get Your Bot Token:** Under the `Bot` tab, click "Reset Token" and copy your new bot token. **Keep this token private.**
3.  **Enable Intents:** For the bot to be able to see members, you must enable the **`Server Members Intent`**. You can find this option under the `Privileged Gateway Intents` section on the Bot page.
4.  **Add Bot to Your Server:** Use the `OAuth2` tab to generate an invite link for your bot with the `bot` scope and `read messages/members` permissions. Invite the bot to the server(s) you want to scrape.
5.  **Get the Guild ID:** Enable Developer Mode in your Discord client (`Settings > Advanced`). Then right-click the server icon and select "Copy ID."

### 3\. Running the Application

1.  Simply run the executable file. The GUI window will launch automatically.
2.  Enter your **Bot Token** into the designated field.
3.  Enter one or more **Guild IDs** in the next field, separated by commas (e.g., `123456789, 987654321, 555444333`).
4.  If you have a proxy service, enter your **proxies** in the next field, also separated by commas.
5.  Click **"Start Scraping"**.

The log window will show the progress, and a CSV file with the member data will be saved to the `output` folder upon completion.

-----

## Troubleshooting

  * **"401 Unauthorized" Error:** Your Bot Token is likely invalid or has expired. Generate a new token from the Discord Developer Portal and try again.
  * **"403 Forbidden" or "404 Not Found" Error:** This error means the bot cannot access the server. Ensure the bot is in the server and that you have enabled the `Server Members Intent` in the Developer Portal.
  * **"Connection Error" from Proxies:** The proxies you provided are not working. This is common with free services. If you're using a paid proxy, double-check that the IP address and port are correct.
  * **Log is Empty:** If the log is blank, ensure your bot has the correct permissions and that your internet connection is stable. If you are using an executable, make sure to grant it any necessary permissions to connect to the internet.
