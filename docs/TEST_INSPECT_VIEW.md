# Inspector test checklist

Use this list after changing the inspector. Start the app, log in, and create a bin.

## Send sample requests

Replace `<bin>` with your bin's name:

```bash
curl http://localhost:3200/<bin>?color=red
curl -X POST http://localhost:3200/<bin> -H "Content-Type: application/json" -d '{"order": 42}'
curl -X POST http://localhost:3200/<bin> -d "name=Ada&role=admin"
curl -X PUT http://localhost:3200/<bin>/orders/42 -H "Content-Type: application/xml" -d "<order/>"
curl -X DELETE http://localhost:3200/<bin>
```

## Check the result

- [ ] All five requests are listed, newest first, with the right method and type
- [ ] Selecting a request shows its body, parameters and headers
- [ ] The PUT request shows the full path
- [ ] **Format JSON** works on the JSON request
- [ ] The copy buttons work, and the copied cURL command replays the request
- [ ] Search filters the list and shows a message when nothing matches
- [ ] Arrow keys move through the list
- [ ] Dragging the divider resizes the panes, and the width is kept after a reload

## Check live updates

- [ ] The status shows **Live**
- [ ] A new request appears without a reload, and the selected request stays open
- [ ] Stopping the app shows **Reconnecting**, and restarting it returns to **Live** (with memory storage, the bin is lost on restart)

## Check access

- [ ] Logged out, the inspector sends you to the login page
- [ ] A private bin does not open in another browser

## Check appearance

- [ ] Light and dark themes
- [ ] Phone width: the list and details are separate screens, with a button to go back
- [ ] An empty bin shows its URL and code examples
