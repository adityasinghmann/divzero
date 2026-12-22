-- Groups the problem list: a topic ("Graphs") holds patterns ("Topological Sort"), and "position"
-- orders the list. All three are NULL for problems that were not given a topic; those come last.
ALTER TABLE "Problem"
    ADD COLUMN "topic" TEXT,
    ADD COLUMN "pattern" TEXT,
    ADD COLUMN "position" INTEGER;
