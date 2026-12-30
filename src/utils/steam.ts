/**
 * Récupère l'AppID du jeu Steam actuellement affiché dans l'UI Gaming Mode / Big Picture.
 * Compatible avec les routes /library/app/<appid> et /steam/app/<appid>.
 */
export function detectCurrentAppId(): number | null {
  try {
    const candidates: string[] = [
      window.location.href,
      window.location.pathname,
      window.location.hash,
    ];

    // Dans Decky / Steam Big Picture, l'URL courante contient souvent /app/<id>
    for (const url of candidates) {
      const match = url.match(/\/(?:library\/)?app\/(\d{2,10})\b/);
      if (match && match[1]) {
        const parsed = parseInt(match[1], 10);
        if (!Number.isNaN(parsed) && parsed > 0) {
          return parsed;
        }
      }
    }

    // Fallback via Router global Steam si disponible
    const router = (window as unknown as { Router?: { MainRunningApp?: { appid?: number } } }).Router;
    if (router?.MainRunningApp?.appid) {
      return Number(router.MainRunningApp.appid);
    }
  } catch {
    // Ignore les erreurs d'accès DOM/Router
  }
  return null;
}
