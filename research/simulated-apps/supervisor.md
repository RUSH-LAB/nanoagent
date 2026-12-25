# Supervisor (apps/supervisor)

The person the agent works for. Modelled on AppWorld's Supervisor app: arXiv 2407.18901v1 (API listings in the appendix) and the README of StonyBrookNLP/appworld at 42b5bcf3. Its code is encrypted and was not opened. Tool and field names are the paper's; descriptions and code are ours, so there is no licence file.

- show_profile: first_name, last_name, email, phone_number, and birthday (2026-01-31) and sex (male, female) when known.
- show_addresses: name (Home), street_address, city, country, and state and zip_code when the address has them.
- show_payment_cards: owner_name, card_name (Visa), card_number, expiry_year, expiry_month, cvv_number. An expired card is listed without a remark.

Left out: show_account_passwords (passwords are neither kept nor shown), show_active_task and complete_task (the harness gives the task and ends the run). Nothing changes the data.

Ours: zip_code, card_number and cvv_number are texts, since a ZIP code may start with a zero. No address or card is marked as the usual one.

Data: `profile`, `addresses`, `payment_cards`. Refused: unknown fields (passwords too), a birthday after the run's date, two addresses of one name, two cards of one number. Card numbers are made up or published test numbers.
