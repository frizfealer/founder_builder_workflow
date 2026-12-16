-- Up Migration

-- Build step 4, slice 2: what Stripe has reported of the subscriptions an account pays the full version by (AD-7). A
-- row is made when a payment page is opened for the account, and its id goes to Stripe with the page, so that each event
-- leads back to the row. Until the first event, every column after `page_status` is null.
CREATE TABLE subscriptions (
  id uuid PRIMARY KEY,
  account_id uuid NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  -- Stripe's id of the payment page, a Checkout Session.
  payment_page_id text NOT NULL UNIQUE,
  -- What the product last knew of the page, in Stripe's words: "complete" once the user is back with the payment made, or
  -- Stripe has said so, which gives no full version; "expired" once it can never be paid.
  page_status text NOT NULL DEFAULT 'open' CHECK (page_status IN ('open', 'complete', 'expired')),
  stripe_subscription_id text UNIQUE,
  stripe_customer_id text,
  -- Stripe's own word: "active"; "past_due" after a failed charge, while Stripe still tries the card; "canceled" once
  -- ended, whether the user cancelled or Stripe gave up, which end_reason tells
  -- (https://docs.stripe.com/billing/subscriptions/overview, "Subscription statuses").
  status text,
  -- The end of the last period paid. A failed charge and a cancellation leave it as it was.
  paid_until timestamptz,
  -- When a cancellation asked for takes effect; null again when the user takes it back.
  cancel_at timestamptz,
  ended_at timestamptz,
  -- Why it was cancelled, in Stripe's words: "cancellation_requested", "payment_failed".
  end_reason text
);
CREATE INDEX subscriptions_account_id ON subscriptions (account_id);
-- An account that could pay on two pages could be charged twice.
CREATE UNIQUE INDEX subscriptions_one_open_page ON subscriptions (account_id) WHERE page_status = 'open';

-- Down Migration

DROP TABLE subscriptions;
