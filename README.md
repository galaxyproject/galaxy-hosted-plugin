# Galaxy

Work with your Galaxy data from an AI assistant: browse histories, upload files, run tools and workflows, and read the results in the chat. Analyses run on the Galaxy site you choose.

![How Galaxy works in your AI app: install the plugin, connect your Galaxy accounts, work in the chat, and manage connections at any time](docs/how-it-works.svg)

## Watch it work

### Install and run a first analysis

1:58. Install Galaxy in Claude, connect an account, upload a file and run an analysis.

https://github.com/user-attachments/assets/73e3d7d0-0d66-4c52-be39-4d5b3fd44571

### Reproduce a published RNA-seq result

0:59. STAR, featureCounts and DESeq2 on usegalaxy.org recover the paper's top gene.

https://github.com/user-attachments/assets/8c0f3c46-779e-4b9b-a1b7-0fd304294b58

### Run a Galaxy Training Network tutorial

1:39. Claude trains a skin lesion classifier, spots data leakage and reruns with a corrected split.

https://github.com/user-attachments/assets/fa327531-987e-4487-aad4-ad732da583ad

### Run it from your phone

1:21. The same tutorial in the Claude iPhone app.

https://github.com/user-attachments/assets/9208eb12-6adc-4440-89ca-7dd9fe9db3d3

## What you need

- A Galaxy account and API key on a [supported site](#connect-your-galaxy-account). Treat the key like a password.
- Claude (Web, Desktop or Code) on a plan with plugins, Codex, ChatGPT Web with Developer mode, or Grok.

The plugin adds the Galaxy tools and the `galaxy-analysis` skill. The service is hosted at `mcp.galaxyproject.org`; there is nothing to deploy.

## Install

### Claude chat — Web or Desktop

1. In the left sidebar of [claude.ai](https://claude.ai) or Claude Desktop, click **Customize**, then **Plugins → Add → Add marketplace**.
2. Enter `goeckslab/galaxy-plugin`, click **Sync**, then **Add** next to **Galaxy**.
3. In the plugin's **Connectors** tab, connect Galaxy and [sign in](#connect-your-galaxy-account).

On a Team or Enterprise plan, an owner may need to allow the connector first.

### Claude Code

```text
/plugin marketplace add goeckslab/galaxy-plugin
/plugin install galaxy-plugin@galaxy-plugins
```

Then run `/mcp` to [sign in](#connect-your-galaxy-account).

### Codex

```sh
codex plugin marketplace add goeckslab/galaxy-plugin
codex plugin add galaxy-plugin@galaxy-plugins
```

If Galaxy shows as not logged in, run `codex mcp login galaxy`. Older versions: open `/plugins` and install **Galaxy** from **galaxy-plugins**.

### ChatGPT Web

ChatGPT needs **Developer mode** and adds the connection and skill separately.

1. Turn on **Settings → Security and login → Developer mode**. In [Plugins](https://chatgpt.com/plugins), choose **Create app**:
   - **Name:** `Galaxy`, **Icon:** [`galaxy-logo.png`](plugins/galaxy-plugin/assets/galaxy-logo.png)
   - **MCP server URL:** `https://mcp.galaxyproject.org/mcp`
   - **Authentication:** `OAuth`, **Client ID:** `galaxy-chatgpt`, no client secret
2. Zip the `plugins/galaxy-plugin/skills/galaxy-analysis` folder from this repository and upload it under **Plugins → Skills → Upload from your computer**.
3. In a new conversation, select both **Galaxy** and **Galaxy Analysis**.

### Grok

Follow the [Grok guide](docs/grok.md).

<details>
<summary>Let an agent install it for you</summary>

Give this prompt to an agent that can operate your browser and apps, such as Claude in Chrome. Replace the target app:

```text
Install Galaxy from https://github.com/goeckslab/galaxy-plugin in <target app,
such as Claude chat, Claude Code, Codex, ChatGPT Web or Grok Build>. Follow the
repository's setup instructions for that app, using computer use to click through
its settings. Install both the Galaxy tools and the bundled galaxy-analysis skill
with all its supporting files, confirm it is available, and verify the connection
with a read-only request. When the Galaxy sign-in page opens, stop and let me sign
in, enter my API key and approve access myself; never type a key or password for me.
If my client cannot make both available, explain the limitation; do not silently
substitute tools-only access.
If you run into any problems, submit a GitHub issue at
https://github.com/goeckslab/galaxy-plugin/issues with the app/version, steps
tried, and error. Never include API keys, OAuth tokens, passwords, private
data, or chat content in the issue.
```

</details>

## Connect your Galaxy account

1. On each Galaxy site, copy your key from **User → Preferences → Manage API key** ([guide](https://training.galaxyproject.org/training-material/faqs/galaxy/preferences_admin_api_key.html)).
2. When your app opens a page on `https://mcp.galaxyproject.org`, check the address, pick your sites and enter each key.
3. Review the access terms and approve.

Supported sites: `usegalaxy.org`, `usegalaxy.eu`, `usegalaxy.org.au`, `usegalaxy.fr`, `usegalaxy.ca`, `test.galaxyproject.org` and CFDE (`galaxy.cfdeworkspace.org`). [Request another site](https://mcp.galaxyproject.org/support#request-site).

Never paste a key into a chat. To add a site, switch accounts or disconnect, ask the assistant for a management link. To disable a key at once, revoke it in Galaxy. See the [privacy notice](https://mcp.galaxyproject.org/privacy); the service is not for clinical or other regulated data.

## Try it

```text
List my connected Galaxy sites and ask me which one to use. Then show my five
most recent histories there, without creating or changing anything.
```

To add data, attach a file and ask the assistant to upload it, or use **Upload files…** on the history card. Always check results against the source: a summary is not scientific validation.

## Troubleshooting

- **Too many approval prompts (Claude):** **Customize → Connectors → Yours → galaxy**. Set **Read-only** and **Interactive** tools to **Always allow**; keep **Write/delete** on **Needs approval**.
- **Authorization fails:** complete one login at a time. Claude Code uses local port **3118**.
- **Duplicate tools:** keep only one Galaxy connection enabled.
- **Analysis still running:** ask for its status instead of submitting it again.

## Support

Open a [GitHub issue](https://github.com/goeckslab/galaxy-plugin/issues) for bugs, installation help or site requests; leave out credentials and private data. For privacy or account concerns, use the [private contact form](https://mcp.galaxyproject.org/support#private-contact).

Published by the Galaxy Project from Penn State University, Johns Hopkins University, Moffitt Cancer Center, and Cleveland Clinic; maintained by Goecks Lab. See the Galaxy logo's [attribution and usage conditions](plugins/galaxy-plugin/assets/README.md).
