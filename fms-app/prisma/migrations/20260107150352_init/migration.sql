-- CreateTable
CREATE TABLE "Farm" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "name" TEXT NOT NULL,
    "lfbIs" TEXT,
    "address" TEXT,
    "createdAt" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" DATETIME NOT NULL
);

-- CreateTable
CREATE TABLE "Field" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "name" TEXT NOT NULL,
    "size" REAL NOT NULL,
    "feldstueckNummer" TEXT,
    "farmId" TEXT NOT NULL,
    "createdAt" DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" DATETIME NOT NULL,
    CONSTRAINT "Field_farmId_fkey" FOREIGN KEY ("farmId") REFERENCES "Farm" ("id") ON DELETE RESTRICT ON UPDATE CASCADE
);

-- CreateTable
CREATE TABLE "CropYear" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "year" INTEGER NOT NULL,
    "fieldId" TEXT NOT NULL,
    "mainCrop" TEXT NOT NULL,
    "catchCrop" TEXT,
    "variety" TEXT,
    "yield" REAL,
    "harvestDate" DATETIME,
    CONSTRAINT "CropYear_fieldId_fkey" FOREIGN KEY ("fieldId") REFERENCES "Field" ("id") ON DELETE RESTRICT ON UPDATE CASCADE
);

-- CreateTable
CREATE TABLE "Operation" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "date" DATETIME NOT NULL,
    "type" TEXT NOT NULL,
    "description" TEXT,
    "cropYearId" TEXT NOT NULL,
    "product" TEXT,
    "amount" REAL,
    "customNotes" TEXT,
    CONSTRAINT "Operation_cropYearId_fkey" FOREIGN KEY ("cropYearId") REFERENCES "CropYear" ("id") ON DELETE RESTRICT ON UPDATE CASCADE
);
