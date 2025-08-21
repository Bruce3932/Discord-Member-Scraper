import requests
import json
import csv
import time
import random
import os
import tkinter as tk
from tkinter import messagebox, scrolledtext
from tkinter import ttk  # Import ttk for the Combobox
import webbrowser

# --- File Paths for Storing Data ---
DATA_FILE = "user_data.json"

# --- Backend Scraping Logic (Modified to be called by the GUI) ---

def get_all_guild_members(guild_id, bot_token, log_widget, proxies=None):
    """
    Fetches all members from a specified Discord guild using the bot token.
    Uses pagination to retrieve up to 1000 members per API call.
    """
    members = []
    last_user_id = None
    
    log_widget.insert(tk.END, f"Starting member extraction for guild ID: {guild_id}\n")
    log_widget.see(tk.END)
    
    while True:
        url = f"https://discord.com/api/v9/guilds/{guild_id}/members?limit=1000"
        if last_user_id:
            url += f"&after={last_user_id}"
            
        headers = {
            "Authorization": f"Bot {bot_token}"
        }

        try:
            response = requests.get(url, headers=headers, proxies=proxies)
            response.raise_for_status()
            chunk = response.json()
            
            if not chunk:
                break
            
            members.extend(chunk)
            last_user_id = chunk[-1]['user']['id']
            log_widget.insert(tk.END, f"Fetched {len(chunk)} members. Total members: {len(members)}\n")
            log_widget.see(tk.END)
            
            time.sleep(random.uniform(1, 3))
            
        except requests.exceptions.RequestException as e:
            log_widget.insert(tk.END, f"Error fetching data: {e}\n")
            log_widget.see(tk.END)
            # Re-raising the exception to be handled by the main GUI loop
            raise e
    
    return members

def export_members_to_csv(members, guild_id, log_widget):
    """
    Exports the list of members to a CSV file in the 'output' directory.
    """
    if not members:
        log_widget.insert(tk.END, f"No members to export for guild ID: {guild_id}.\n")
        log_widget.see(tk.END)
        return
    
    if not os.path.exists('output'):
        os.makedirs('output')

    filename = f"output/members_{guild_id}.csv"
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['User ID', 'Username', 'Global Name'])
        for member in members:
            user_data = member.get('user', {})
            writer.writerow([user_data.get('id'), user_data.get('username'), user_data.get('global_name')])
            
    log_widget.insert(tk.END, f"Successfully exported {len(members)} members to {filename}.\n")
    log_widget.see(tk.END)

# --- Data Persistence Functions ---

def load_user_data():
    """
    Loads user data (tokens, guilds, proxies, invite URLs) from a JSON file.
    Returns default empty lists if the file doesn't exist.
    """
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {'tokens': [], 'guilds': [], 'proxies': [], 'invite_urls': []}

def save_user_data(token, guilds, proxies, invite_url=None):
    """
    Saves user data to a JSON file, adding new items if they don't exist.
    Handles comma-separated lists for guilds and proxies.
    """
    data = load_user_data()

    # Add token if it's new
    if token and token not in data['tokens']:
        data['tokens'].append(token)
    
    # Add new guilds from comma-separated input
    guild_list = [g.strip() for g in guilds.split(',') if g.strip()]
    for guild in guild_list:
        if guild and guild not in data['guilds']:
            data['guilds'].append(guild)
            
    # Add new proxies from comma-separated input
    proxy_list = [p.strip() for p in proxies.split(',') if p.strip()]
    for proxy in proxy_list:
        if proxy and proxy not in data['proxies']:
            data['proxies'].append(proxy)

    # Add new invite URL if it's new
    if invite_url and invite_url not in data['invite_urls']:
        data['invite_urls'].append(invite_url)
            
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# --- GUI Application Class ---

class DiscordScraperApp:
    def __init__(self, master):
        self.master = master
        master.title("Discord Data Extractor")
        master.geometry("600x500") 
        master.configure(bg="#2c2f33")

        self.user_data = load_user_data()

        # --- UI Elements with Comboboxes for history ---
        
        self.label_token = tk.Label(master, text="Bot Token:", bg="#2c2f33", fg="white")
        self.label_token.pack(pady=(10, 0))
        self.combo_token = ttk.Combobox(master, width=47, values=self.user_data['tokens'])
        self.combo_token.pack(pady=5)
        
        self.label_guilds = tk.Label(master, text="Guild IDs (comma-separated):", bg="#2c2f33", fg="white")
        self.label_guilds.pack(pady=(10, 0))
        self.combo_guilds = ttk.Combobox(master, width=47, values=self.user_data['guilds'])
        self.combo_guilds.pack(pady=5)
        
        self.label_proxies = tk.Label(master, text="Proxies (optional, comma-separated):", bg="#2c2f33", fg="white")
        self.label_proxies.pack(pady=(10, 0))
        self.combo_proxies = ttk.Combobox(master, width=47, values=self.user_data['proxies'])
        self.combo_proxies.pack(pady=5)

        self.run_button = tk.Button(master, text="Start Scraping", command=self.run_scraper, bg="#7289da", fg="white", activebackground="#677bc4", relief=tk.FLAT)
        self.run_button.pack(pady=10)

        self.invite_button = tk.Button(master, text="Get Invite Link", command=self.get_invite_link, bg="#99aab5", fg="white", activebackground="#8f99a3", relief=tk.FLAT, state=tk.DISABLED)
        self.invite_button.pack(pady=5)

        self.log_text = scrolledtext.ScrolledText(master, width=70, height=10, bg="#23272a", fg="#00ff00", insertbackground="white")
        self.log_text.pack(pady=10)


    def run_scraper(self):
        """
        Main function to orchestrate the scraping process, including input validation,
        saving data, and handling API errors.
        """
        self.log_text.delete(1.0, tk.END)
        self.run_button.config(state=tk.DISABLED)
        self.invite_button.config(state=tk.DISABLED)

        # Get values from Comboboxes
        bot_token = self.combo_token.get().strip()
        guild_ids_str = self.combo_guilds.get().strip()
        guild_ids = [g.strip() for g in guild_ids_str.split(',') if g.strip()]
        proxy_list_str = self.combo_proxies.get().strip()
        proxy_list = [p.strip() for p in proxy_list_str.split(',') if p.strip()]

        if not bot_token:
            messagebox.showerror("Input Error", "Bot Token is required. Please paste your token.")
            self.run_button.config(state=tk.NORMAL)
            return
        
        if not guild_ids:
            messagebox.showerror("Input Error", "At least one Guild ID is required. Please paste your server IDs.")
            self.run_button.config(state=tk.NORMAL)
            return

        # Save all user inputs
        save_user_data(bot_token, guild_ids_str, proxy_list_str)

        proxies = None
        if proxy_list:
            proxy = random.choice(proxy_list)
            proxies = {"http": proxy, "https": proxy}
            self.log_text.insert(tk.END, f"Using proxy: {proxy}\n")
            self.log_text.see(tk.END)
        
        enable_invite_button = False

        for guild_id in guild_ids:
            try:
                all_members = get_all_guild_members(guild_id, bot_token, self.log_text, proxies)
                if all_members:
                    export_members_to_csv(all_members, guild_id, self.log_text)
            
            except requests.exceptions.HTTPError as err:
                if err.response.status_code == 401:
                    messagebox.showerror("API Error", f"401 Unauthorized: Your Bot Token is likely invalid or expired.\n\nFailed on Guild ID: {guild_id}")
                    break
                elif err.response.status_code in [403, 404]:
                    messagebox.showerror("API Error", f"The bot is not in this server or lacks the 'Server Members Intent'.\n\nPlease invite the bot to this server. Failed on Guild ID: {guild_id}")
                    enable_invite_button = True
                    break 
                else:
                    messagebox.showerror("API Error", f"An HTTP error occurred: {err}\n\nFailed on Guild ID: {guild_id}")
                    break
            except requests.exceptions.RequestException as e:
                messagebox.showerror("Connection Error", f"A connection error occurred: {e}. Check your internet connection or proxy settings.")
                break 
            
            self.log_text.insert(tk.END, "-" * 50 + "\n")
            self.log_text.see(tk.END)
        
        self.log_text.insert(tk.END, "Scraping process finished!\n")
        self.log_text.see(tk.END)
        
        if enable_invite_button:
            self.invite_button.config(state=tk.NORMAL)
        self.run_button.config(state=tk.NORMAL)
        
    def get_invite_link(self):
        """
        Creates a new window that prompts the user for a Discord invite URL.
        """
        prompt_window = tk.Toplevel(self.master)
        prompt_window.title("Enter Invite URL")
        prompt_window.geometry("400x150")
        prompt_window.configure(bg="#2c2f33")

        prompt_label = tk.Label(prompt_window, text="Paste your invite URL here:", bg="#2c2f33", fg="white")
        prompt_label.pack(pady=10)
        
        # Use a Combobox for the URL input
        url_combo = ttk.Combobox(prompt_window, width=50, values=self.user_data['invite_urls'])
        url_combo.pack(pady=5)
        
        def open_url():
            invite_url = url_combo.get().strip()
            if invite_url:
                # Save the new URL to the user data before opening
                save_user_data(None, "", "", invite_url)
                webbrowser.open(invite_url)
                prompt_window.destroy()
            else:
                messagebox.showerror("Error", "URL cannot be empty.")

        open_button = tk.Button(prompt_window, text="Go", command=open_url, bg="#7289da", fg="white", activebackground="#677bc4", relief=tk.FLAT)
        open_button.pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = DiscordScraperApp(root)
    root.mainloop()
