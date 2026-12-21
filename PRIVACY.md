# Gleanings Privacy Policy

Gleanings is a macOS knowledge-base and conversation-management project maintained by Jingxian Zhang. This policy describes the data handled by the distributed software.

## Data and purposes

- **Knowledge base:** Markdown notes, sources, ideas, projects, links and decisions you ask Gleanings to record. Gleanings stores them in your selected vault, including its local Git history, to make earlier work available to you and your agent.
- **Conversation history:** When you enable background sync or request history processing, Gleanings reads supported Claude Code and Codex conversation files. These can include personal information, prompts, replies, project information and tool outputs. With automatic sync enabled, Gleanings archives the original supported interactive conversations on your Mac and extracts relevant knowledge from conversation text.
- **Settings and operational data:** Gleanings stores the vault path, preferences, sync state, usage estimates and local job logs to run and troubleshoot the software. The optional Anthropic API key can be saved in your macOS Keychain for authentication to Anthropic.

## Processing and recipients

Gleanings has no developer-operated account database, cloud knowledge-base storage or analytics service. It stores its vault and original conversation archive locally. When you request an AI-assisted operation or enable background model processing, relevant material is provided to the AI service you use (OpenAI or Anthropic), under your own account. Web research may retrieve requested public URLs or use the agent's search service. The relevant service's own privacy policies and account data controls apply to that processing.

- [OpenAI privacy policy](https://openai.com/policies/privacy-policy/)
- [Anthropic privacy policy](https://www.anthropic.com/legal/privacy)

If you independently configure remote Git synchronization, backup or another service for your files, those services may also receive the files according to your choices.

## Location, retention and control

- The vault lives in the folder you choose. Git history can retain older versions of notes. You control the folder and its backups, including deletion of its Git history.
- Original conversation snapshots are stored separately under `~/.local/share/gleanings/archive/`. They are kept until you remove the archive. The `archive status` command identifies the archive directory for your vault. Source conversation deletion, disabling sync and uninstalling Gleanings do not delete these copies.
- You can turn off background sync and archiving in Gleanings settings. You can choose whether to process past conversations and which model account is used for background processing. Removing Gleanings stops its installed background service and removes its installed files, recorded settings and saved API key. The vault and original conversation archive remain under your control.
- To delete retained Gleanings data, first turn off background sync, then locate the vault and the archive directory using Gleanings settings and `archive status` and remove the data you wish to delete. Deletion of the Gleanings copies does not delete the source conversations in Claude Code or Codex or data retained by AI providers.

Only process conversations and documents you are authorized to use. Avoid entering access secrets or other restricted personal data in conversations or notes. Use a vault location that matches your confidentiality and backup requirements.

## Support

For questions about this policy or Gleanings, use the [project's GitHub support channel](https://github.com/JingHYK/gleanings/issues). Avoid sharing private conversation content, credentials or personal information in public issues.
