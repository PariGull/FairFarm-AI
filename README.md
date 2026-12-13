# FairFarm AI

A farmer-friendly farm finance dashboard built with Next.js for deployment on Vercel.

## Vercel interface

- Simple overview of recorded income, expenses, profit/loss and record count.
- Manual income and expense entry in PKR.
- Receipt-image OCR in the browser using Tesseract.js (English).
- Editable receipt draft; the farmer must verify extracted values before saving.
- Expense category breakdown and plain-language explanations.
- Responsive layout for mobile and desktop.
- Browser-local storage for this first version; no account or cloud database is configured.

## Existing Python document intelligence

The original `document_ai/` Python package is retained. It contains OCR/text extraction, receipt field extraction, transaction classification, normalization, validation and duplicate suggestions. Its OCR pipeline depends on Tesseract and, for scanned PDFs, Poppler. Those native executables are not automatically available in a standard Vercel deployment.

The Vercel UI therefore uses browser-side Tesseract.js for English image receipts in this initial version. PDF OCR and Urdu OCR are not enabled in this frontend yet.

## Run locally

Install Node.js 20 or later, then run:

    npm install
    npm run dev

Open http://localhost:3000.

## Deploy on Vercel

1. Import this GitHub repository into Vercel.
2. Select the `feature/vercel-farmer-friendly-ui` branch until the pull request is reviewed and merged, or deploy the merged `main` branch.
3. Use the Next.js framework preset and `npm run build` as the build command.
4. No environment variables are required for the current interface.

## Scope and important limitations

This is a functional frontend prototype, not yet a multi-user production finance system. Records are stored only in the current browser on the current device. There is no authentication, database, cloud backup, or server-side Python API connection yet. Add secure authentication, database persistence, server-side validation and backup before storing important farm records or using it commercially.

Profit is calculated as recorded income minus recorded expenses. Potential savings are not fabricated: a high cost is not automatically waste, and optimization requires farm-specific crop, acreage, yield, input and resource constraints.
