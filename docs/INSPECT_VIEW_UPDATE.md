# Inspector guide

Open a bin's inspector at `/<bin-name>?inspect`. You must be logged in. It works like an Outlook mailbox: your bins, the list of requests, and the selected request.

## Panes

- **Bins:** your 10 newest bins, with request counts
- **Requests:** number, time received, method, content type, size and sender's IP address, newest first. Unread requests are marked.
- **Details:** body, query parameters, form parameters, headers, and a cURL command that replays the request

On a phone, the list and details are separate screens.

## What you can do

- **Search** the list with the box above it
- **Resize** the panes by dragging the divider; your browser remembers the width
- **Copy** the bin URL, the body or the cURL command
- **Format** a JSON body

## Live updates

New requests appear as they arrive, and your selected request stays open. The status shows **Live** when connected and **Reconnecting** when the connection drops. After reconnecting, the list catches up by itself.

## Keyboard

| Where | Key | Action |
|---|---|---|
| Request list | Up, Down | Previous or next request |
| Request list | Home, End | First or last request |
| Request list | Enter, Space | Open the request |
| Pane divider | Left, Right | Resize the panes |

## Limits

- A bin keeps the newest `MAX_REQUESTS` requests.
- The raw body is cut off after `MAX_RAW_SIZE` characters.

See the [configuration reference](CONFIG_UPDATE.md).
