import "./globals.css";
import StoreProvider from "@/lib/StoreProvider";
import QueryProvider from "@/lib/QueryProvider";

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body className="h-full w-full">
        <StoreProvider>
          <QueryProvider>{children}</QueryProvider>
        </StoreProvider>
      </body>
    </html>
  );
}
