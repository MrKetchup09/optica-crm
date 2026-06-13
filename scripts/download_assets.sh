#!/bin/bash
# Download Bootstrap and FontAwesome for offline use
echo "Descargando Bootstrap 5.3..."
curl -L "https://github.com/twbs/bootstrap/releases/download/v5.3.3/bootstrap-5.3.3-dist.zip" -o /tmp/bootstrap.zip
unzip -o /tmp/bootstrap.zip -d /tmp/bootstrap_extracted
cp /tmp/bootstrap_extracted/bootstrap-5.3.3-dist/css/bootstrap.min.css static/css/
cp /tmp/bootstrap_extracted/bootstrap-5.3.3-dist/js/bootstrap.bundle.min.js static/js/

echo "Descargando FontAwesome 6..."
curl -L "https://use.fontawesome.com/releases/v6.5.2/fontawesome-free-6.5.2-web.zip" -o /tmp/fa.zip
unzip -o /tmp/fa.zip -d /tmp/fa_extracted
cp /tmp/fa_extracted/fontawesome-free-6.5.2-web/css/all.min.css static/css/
mkdir -p static/webfonts
cp /tmp/fa_extracted/fontawesome-free-6.5.2-web/webfonts/* static/webfonts/

echo "Assets descargados correctamente."
