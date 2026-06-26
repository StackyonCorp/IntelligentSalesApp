graph TD
    A[Vapi.ai Voice Engine] -->|Outbound Call| B(Human Prospect)
    B -->|Audio Stream| A
    A -->|1. Call Ends| C{Call Analysis Engine}
    C -->|2. Webhook: end-of-call-report| D
    D -->|3. HTTP 200 OK| A
    D -->|4. Parse JSON & Transcript| E
    E -->|5. HTTP POST /v0/base/table| F
    G -->|6. Fetch Records| F
    G -->|7. Display Audio & Insights| H((End User / Manager))