-- "Ada" and "ada" are the same name from now on. The API checks this at sign-up; the unique index
-- also covers two sign-ups at the same moment. Where such pairs exist already nobody loses an
-- account: the index is then an ordinary one, and only new pairs are refused.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM "User" GROUP BY lower("username") HAVING count(*) > 1) THEN
        CREATE INDEX "idx_user_username_lower" ON "User" (lower("username"));
    ELSE
        CREATE UNIQUE INDEX "idx_user_username_lower" ON "User" (lower("username"));
    END IF;
END $$;
