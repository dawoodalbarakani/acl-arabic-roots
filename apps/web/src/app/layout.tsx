import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = { title: 'معجم البركاني | الجذور العربية', description: 'منصة استكشاف الجذور العربية ومصادرها المعجمية.' };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="ar" dir="rtl"><body>{children}</body></html>; }
