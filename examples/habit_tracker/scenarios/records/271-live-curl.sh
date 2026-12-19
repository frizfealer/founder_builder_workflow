#!/bin/bash
# Checks a deployed habit tracker from outside, with curl, signed in as no one:
#   bash 271-live-curl.sh https://habit-tracker-lxog.onrender.com
# Prints each request as a command, then the answer's body and HTTP status, and exits 1 when an answer is not the one
# expected.
#
# Send only a read, or a request that would change no one's data if the product's refusal were missing: its body, or the
# lack of one, is what the endpoint answers 400 to; its id is missing or names nothing; or its event is of a type the
# product does nothing with. Two requests have nothing of that kind to get wrong, and are harmless for another reason:
# - POST /api/test/google/token only answers, and stores nothing.
# - POST /api/payment/manage would, for an account with a payment to manage, open a page of Stripe's customer portal,
#   which changes nothing of the payment until someone uses it.
set -u
address="${1:?the address of the product, such as https://habit-tracker-lxog.onrender.com}"
wrong=0

# expect <HTTP status> <body> <curl arguments>...
expect() {
  local status="$1" body="$2" answer argument
  shift 2
  printf '$ curl'
  for argument in "$@"; do
    case "$argument" in
      *[!A-Za-z0-9_./:-]*) printf " '%s'" "$argument" ;;
      *) printf ' %s' "$argument" ;;
    esac
  done
  answer="$(curl -sS --max-time 60 -w '\nHTTP %{http_code}' "$@" 2>&1)"
  printf '\n%s\n' "$answer"
  if [ "$answer" != "$body"$'\n'"HTTP $status" ]; then
    printf 'NOT AS EXPECTED: HTTP %s %s\n' "$status" "$body"
    wrong=$((wrong + 1))
  fi
  echo
}

json='content-type: application/json'

echo '--- The product is up'
expect 200 '{"ok":true}' "$address/api/health"

echo '--- The address for events: no signature, then a false one'
event='{"id":"evt_live_check_271","object":"event","type":"live.check","data":{"object":{}}}'
# In the form of Stripe's own and of this moment, so that only the secret is wrong.
now="$(date +%s)"
false_signature="$(printf '%s' "$now.$event" | openssl dgst -sha256 -hmac 'a made-up secret' | sed 's/^.* //')"
refused='{"error":"the signature is not valid"}'
expect 400 "$refused" -X POST -H "$json" --data "$event" "$address/api/payment/events"
expect 400 "$refused" -X POST -H "$json" -H "Stripe-Signature: t=$now,v1=$false_signature" --data "$event" \
  "$address/api/payment/events"

echo '--- The endpoints for a signed-in user that build step 4 added'
signed_out='{"error":"sign in first"}'
expect 401 "$signed_out" "$address/api/payment"
expect 401 "$signed_out" -X POST -H "$json" --data '{}' "$address/api/payment"
expect 401 "$signed_out" -X POST "$address/api/payment/manage"
expect 401 "$signed_out" -X PUT -H "$json" --data '{}' "$address/api/habits/active"
expect 401 "$signed_out" -X PUT -H "$json" --data '{}' "$address/api/habits/working"

echo '--- Where the payment page sends the browser back to: on to the settings, with no one signed in too'
expect 303 "$address/settings" -w '%{redirect_url}\nHTTP %{http_code}' "$address/api/payment/return"

echo '--- The movable clock'
not_found='{"error":"not found"}'
expect 404 "$not_found" "$address/api/test/clock"
expect 404 "$not_found" -X PUT -H "$json" --data '{}' "$address/api/test/clock"

echo '--- The stand-in for Stripe: each address, with each method it has'
stand_in="$address/api/test/stripe"
expect 404 "$not_found" -X PUT -H "$json" --data '{}' "$stand_in"
expect 404 "$not_found" -X POST -H "$json" --data '{}' "$stand_in/report"
expect 404 "$not_found" "$stand_in/pay/live-check-271"
expect 404 "$not_found" -X POST "$stand_in/pay/live-check-271"
expect 404 "$not_found" "$stand_in/portal/live-check-271"
expect 404 "$not_found" -X POST "$stand_in/portal/live-check-271"
expect 404 "$not_found" -X POST "$stand_in/v1/checkout/sessions"
expect 404 "$not_found" "$stand_in/v1/checkout/sessions/live-check-271"
expect 404 "$not_found" -X POST "$stand_in/v1/checkout/sessions/live-check-271/expire"
expect 404 "$not_found" -X POST "$stand_in/v1/billing_portal/sessions"
expect 404 "$not_found" "$stand_in/v1/subscriptions/live-check-271"
expect 404 "$not_found" -X PUT -H "$json" --data '[]' "$stand_in/v1/subscriptions/live-check-271"

echo '--- The other test switches and stand-ins, from before build step 4'
expect 404 "$not_found" -X PUT -H "$json" --data '{}' "$address/api/test/fixed-user"
expect 404 "$not_found" -X PUT -H "$json" --data '{}' "$address/api/test/failing-check-ins"
expect 404 "$not_found" "$address/api/test/emails"
expect 404 "$not_found" -X PUT -H "$json" --data '{}' "$address/api/test/google"
expect 404 "$not_found" "$address/api/test/google/authorize"
expect 404 "$not_found" -X POST "$address/api/test/google/token"

if [ "$wrong" -gt 0 ]; then
  echo "$wrong answers are not as expected."
  exit 1
fi
echo 'Every answer is as expected.'
