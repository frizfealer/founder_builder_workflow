-- Up Migration

-- Sign-in (build order step 2): Better Auth's own tables, as Better Auth 1.7 asks for them with the options of
-- lib/auth.ts, under names of our own; their columns keep Better Auth's names. An auth_users row is a person who has
-- signed in, by one email address; an auth_accounts row is one way they sign in other than by a link, such as Google.

CREATE TABLE auth_users (
  "id" text NOT NULL PRIMARY KEY,
  "name" text NOT NULL,
  "email" text NOT NULL UNIQUE,
  "emailVerified" boolean NOT NULL,
  "image" text,
  "createdAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
  "updatedAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE auth_sessions (
  "id" text NOT NULL PRIMARY KEY,
  "expiresAt" timestamptz NOT NULL,
  "token" text NOT NULL UNIQUE,
  "createdAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
  "updatedAt" timestamptz NOT NULL,
  "ipAddress" text,
  "userAgent" text,
  "userId" text NOT NULL REFERENCES auth_users ("id") ON DELETE CASCADE
);
CREATE INDEX auth_sessions_user_id ON auth_sessions ("userId");

CREATE TABLE auth_accounts (
  "id" text NOT NULL PRIMARY KEY,
  "accountId" text NOT NULL,
  "providerId" text NOT NULL,
  "userId" text NOT NULL REFERENCES auth_users ("id") ON DELETE CASCADE,
  "accessToken" text,
  "refreshToken" text,
  "idToken" text,
  "accessTokenExpiresAt" timestamptz,
  "refreshTokenExpiresAt" timestamptz,
  "scope" text,
  "password" text,
  "createdAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
  "updatedAt" timestamptz NOT NULL
);
CREATE INDEX auth_accounts_user_id ON auth_accounts ("userId");

-- A sign-in link sent by email, and the state of a Google sign-in under way, until used or expired.
CREATE TABLE auth_verifications (
  "id" text NOT NULL PRIMARY KEY,
  "identifier" text NOT NULL,
  "value" text NOT NULL,
  "expiresAt" timestamptz NOT NULL,
  "createdAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
  "updatedAt" timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL
);
CREATE INDEX auth_verifications_identifier ON auth_verifications ("identifier");

-- The account a person who signs in acts as (AD-7), made at their first request after sign-up (lib/account.ts).
-- Empty only for the tracer's fixed user, whom no sign-in reaches.
ALTER TABLE accounts ADD COLUMN user_id text UNIQUE REFERENCES auth_users ("id") ON DELETE CASCADE;

-- Down Migration

ALTER TABLE accounts DROP COLUMN user_id;
DROP TABLE auth_verifications;
DROP TABLE auth_accounts;
DROP TABLE auth_sessions;
DROP TABLE auth_users;
