# Panel de control central CTMIA deployment

Standard CTMIA flow:

- `develop` deploys to DEV at `https://ctmia.apponline.es/test-center/dev/`.
- `main` plus immutable tags deploy to production at `https://ctmia.apponline.es/test-center/`.
- Production promotion must be explicitly requested.
- Rollback uses a previous immutable tag through the dispatcher.

Runtime ports:

- PROD: `127.0.0.1:8100`
- DEV: `127.0.0.1:18100`

Public metadata:

- `GET /api/health`
- `GET /api/version`
