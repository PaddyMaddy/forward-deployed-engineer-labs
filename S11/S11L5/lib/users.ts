// Sample users for the practice app. In production: your identity provider (Microsoft Entra ID, Okta, Auth0 ...)
// over OpenID Connect, or a maintained library; never a hand-made user table with plain passwords.
import "server-only";
import { scryptSync, timingSafeEqual } from "node:crypto";
import type { Role } from "./definitions";

type User = { id: string; name: string; email: string; role: Role; hash: string };

const USERS: User[] = [
  { id: "u_paddy", name: "Paddy", email: "paddy@paddymaddy.com", role: "admin",
    hash: "scrypt$16384$8$1$Z-hOEGFBYGE9J2UAV0l27g$wJsAoCOCokycfxB56GA-sX7O_Y6jwXx6wCrYZXBDI34" },
  { id: "u_maddy", name: "Maddy", email: "maddy@paddymaddy.com", role: "agent",
    hash: "scrypt$16384$8$1$-1m2mOzQHCF5FCx0l7yKYw$Micaf_4eWgJaBwL7ScBTktaDojpHiVv9Y_ro8MlMilU" },
];

function verifyPassword(password: string, stored: string): boolean {
  const [, n, r, p, salt, hash] = stored.split("$");
  const expected = Buffer.from(hash!, "base64url");
  const actual = scryptSync(password, salt!, expected.length, { N: Number(n), r: Number(r), p: Number(p) });
  return timingSafeEqual(actual, expected);                       // constant time
}

const DUMMY = USERS[0]!.hash;

export function checkCredentials(email: string, password: string): Omit<User, "hash"> | null {
  const user = USERS.find((u) => u.email === email);
  const ok = verifyPassword(password, user?.hash ?? DUMMY);         // same work for unknown emails: no timing leak
  if (!user || !ok) return null;
  const { hash: _hash, ...safe } = user;
  return safe;
}

export function findUser(id: string): Omit<User, "hash"> | null {
  const u = USERS.find((x) => x.id === id);
  if (!u) return null;
  const { hash: _hash, ...safe } = u;
  return safe;
}
