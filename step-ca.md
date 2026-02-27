# 🔐 Windows / Linux Manual Root CA CLIENT's PC Installation (Step-CA)

This guide explains how to manually establish trust between a Windows client machine and a Step-CA server by installing the Root CA certificate into the Local Machine certificate store.

---

## 1️⃣ Windows Manual Root CA Installation

Follow these steps carefully to ensure the certificate is trusted system-wide.

## Step 1 : Map the Domain (Hosts File)

Open Notepad as Administrator.

Open C:\Windows\System32\drivers\etc\hosts.

Add this line at the bottom: 192.168.x.x testing.ai.local (Replace with your Server's IP).

Save and close.


---

## Step 2 : Transfer the Certificate

Before beginning, ensure the Root CA certificate is available on the client machine.


 **Copy the file**  
Transfer the `root_ca.crt` file from server to the client PC using one of the following methods:
- USB drive
- Network share
- SCP

Place the file in an easy-to-access location such as:
- Desktop
- Downloads folder

---

## Step 3 : Open the Local Machine Certificate Store


- **Open Run dialog**
 Press `Win + R`

- **Launch certificate manager**
certlm.msc

To trust the CA system-wide, you must import it into the **Local Machine** store.

---

## Step 4 : Import to Trusted Root Certification Authorities

Click Place all  certificate in store , then Browse to select your file.

Ensure the store is set to Trusted Root Certification Authorities and click Next.

Click Finish. You should see "The import was successful".

---

## Step 5 : Access the Webpage
On the client PC, open Chrome or Edge.

Type the full URL into the address bar  https://xxx.xx.xx

---

## NOTE
If your network is not working properly,  you should use the ping command as your first troubleshooting step. It is the simplest way to see if the client PC and the server PC can actually communicate with each other over the network.

`ping 192.168.x.x` # Replace with your Server's IP address

`ping testing.ai.local` # check if your Hosts file edit is working


---


## 2️⃣ Linux Manual Root CA Installation

For Ubuntu/Debian-based systems, follow these terminal commands to update the system trust store.



## Step 1 : Transfer and Install the Certificate
Before you can use https, the Linux system must trust your Root CA.

Transfer: Move root_ca.crt from your server to the Linux client (e.g., to your home directory).

- Copy to Store: Move the file to the system's certificate directory.

`sudo cp ~/root_ca.crt /usr/local/share/ca-certificates/my-local-ca.crt`

- Update Trust: Refresh the system's certificate store.

`sudo update-ca-certificates`

You should see a message saying "1 added".

---

## Step 2 : Map the Domain (Hosts File)
Since you are using ttexx.xx.xx, you must tell Linux where that domain lives.

- Open the file: Use the nano editor with administrative privileges.

`sudo nano /etc/hosts`

- Add Entry: At the bottom of the file, add your server's IP and domain.

192.168.x.x  testing.ai.local   #plaintext

Save: Press Ctrl + O, then Enter. Exit with Ctrl + X.

---

## Step 3 : Access the Site
Open Browser: Open Firefox or Chrome on your Linux machine.

Enter URL: Navigate to https://xxxx.xx.x.

Verify: Look for the Lock Icon next to the URL, confirming the manual CA installation worked.





