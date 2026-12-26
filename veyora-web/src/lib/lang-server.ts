import "server-only";
import { cookies } from "next/headers";
import { DICTS, isLang, LANG_COOKIE, type Lang } from "@/lib/i18n";

export async function getLang(): Promise<Lang> {
  const value = (await cookies()).get(LANG_COOKIE)?.value;
  return isLang(value) ? value : "en";
}

export const getDict = async () => DICTS[await getLang()];
