// Browser image requests may remain pending indefinitely, e.g. when a preview
// proxy fails to complete a request. Make the failing resource actionable.
export function loadImage(url, {timeoutMs = 15000, ImageType = Image} = {}) {
  return new Promise((resolve, reject) => {
    const image = new ImageType();
    const finish = (error) => {
      clearTimeout(timer);
      image.onload = image.onerror = null;
      if (error) {
        // Release a stuck request; handlers are already detached.
        image.src = '';
        reject(error);
      } else resolve(image);
    };
    const timer = setTimeout(() => finish(new Error(`Истекло время загрузки: ${url}`)), timeoutMs);
    image.onload = () => finish();
    image.onerror = () => finish(new Error(`Не удалось загрузить: ${url}`));
    image.src = url;
  });
}
