set -euo pipefail

source_name=${1:?Usage: bash dataset/download_sources.sh SOURCE [archive-directory]}
dest=${2:-archives}
mkdir -p "$dest"

download() {
    curl --fail --location --retry 3 --continue-at - --output "$dest/$1" "$2"
}

case "$source_name" in
    sn7)
        aws s3 cp s3://spacenet-dataset/spacenet/SN7_buildings/tarballs/SN7_buildings_train.tar.gz "$dest/"
        ;;
    flair2)
        base=https://storage.gra.cloud.ovh.net/v1/AUTH_366279ce616242ebb14161b7991a8461/defi-ia/flair_data_2
        download flair_sen_train.zip "$base/flair_sen_train.zip"
        download flair_2_sen_test.zip "$base/flair_2_sen_test.zip"
        ;;
    pastis-r)
        download PASTIS-R.zip 'https://zenodo.org/records/5735646/files/PASTIS-R.zip?download=1'
        ;;
    dynearth)
        printf '%s\n' 'Obtain the original Planet Fusion surface reflectance archive from:' 'https://mediatum.ub.tum.de/1650201'
        ;;
    sdsu)
        printf '%s\n' 'Open "Download the Original Dataset Archive" on:' 'https://github.com/youngsunjang/SDSU_MidWest_Flood_2019'
        ;;
    *)
        printf '%s\n' 'Choose: sn7, dynearth, sdsu, flair2, pastis-r' >&2
        exit 2
        ;;
esac
