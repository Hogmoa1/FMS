
const { PrismaClient } = require('@prisma/client');

async function main() {
    console.log('Testing Prisma Client connection options...');

    const combinations = [
        { datasources: { db: { url: process.env.DATABASE_URL } } },
        { datasourceUrl: process.env.DATABASE_URL },
        { url: process.env.DATABASE_URL },
        { connection: { url: process.env.DATABASE_URL } },
        { connectionString: process.env.DATABASE_URL },
        { adapter: null } // Just to see error
    ];

    for (const opts of combinations) {
        console.log('--- Testing options:', JSON.stringify(opts));
        try {
            const prisma = new PrismaClient(opts);
            console.log('Constructor SUCCESS');
            await prisma.$connect();
            console.log('Connect SUCCESS');
            await prisma.$disconnect();
            return; // found it
        } catch (e) {
            console.log('FAILED:', e.message.split('\n')[0]);
        }
    }
}

process.env.DATABASE_URL = "file:./dev.db";
main();
