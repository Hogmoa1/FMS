/*
  Warnings:

  - You are about to drop the column `customNotes` on the `Operation` table. All the data in the column will be lost.
  - Added the required column `updatedAt` to the `Operation` table without a default value. This is not possible if the table is not empty.

*/
-- AlterTable
ALTER TABLE "CropYear" ADD COLUMN "n_saldo_effect" REAL;

-- RedefineTables
PRAGMA defer_foreign_keys=ON;
PRAGMA foreign_keys=OFF;
CREATE TABLE "new_Operation" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "date" DATETIME NOT NULL,
    "type" TEXT NOT NULL,
    "description" TEXT,
    "cropYearId" TEXT NOT NULL,
    "product" TEXT,
    "amount" REAL,
    "unit" TEXT,
    "n_total" REAL,
    "n_available" REAL,
    "p2o5" REAL,
    "k2o" REAL,
    "images" TEXT,
    "createdAt" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" DATETIME NOT NULL,
    CONSTRAINT "Operation_cropYearId_fkey" FOREIGN KEY ("cropYearId") REFERENCES "CropYear" ("id") ON DELETE RESTRICT ON UPDATE CASCADE
);
INSERT INTO "new_Operation" ("amount", "cropYearId", "date", "description", "id", "product", "type") SELECT "amount", "cropYearId", "date", "description", "id", "product", "type" FROM "Operation";
DROP TABLE "Operation";
ALTER TABLE "new_Operation" RENAME TO "Operation";
PRAGMA foreign_keys=ON;
PRAGMA defer_foreign_keys=OFF;
