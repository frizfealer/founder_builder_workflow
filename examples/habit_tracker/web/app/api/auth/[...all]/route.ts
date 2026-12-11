import { handleAuthRequest } from "../../../../lib/auth";

// Better Auth's endpoints under /api/auth/ (lib/auth.ts): signing in with Google or a link sent by email, the session,
// and signing out.
export const GET = handleAuthRequest;
export const POST = handleAuthRequest;
