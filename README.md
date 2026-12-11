<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img alt="Liaqat Ali, full-stack developer in Lahore. A request travels from the interface through the API to the database and back." src="assets/banner-light.svg" width="100%">
</picture>

<br>

I'm a full-stack developer in Lahore, Pakistan. I take products from an empty repository to a deployed app, on the web and on phones. On most projects I own every layer: I design the database schema, write the API, build the web and mobile interfaces on top of it, then set up the builds and deploys that ship it.

My recent work includes a multi-tenant delivery dispatch system, two mobile apps, a reseller storefront and a school management system. I'm currently building the Orion Intelligence mobile app. Sign-in and sessions are done, and the home screen and global search are next.

<br>

## Selected work

These are private client and product repositories, so I describe them here instead of linking to them.

### Dispatch Engine

A multi-tenant delivery dispatch system. Dispatchers assign and track orders, customers follow their delivery on a public tracking page and drivers work from a mobile app.

- Four apps in one Nx monorepo: an Angular dispatcher console, an Angular public tracking site, a React Native driver app and a FastAPI backend
- Shared TypeScript domain types, API contracts and a typed HTTP client used by every app
- Background jobs on Redis and Celery, and push notifications to drivers through Firebase Cloud Messaging
- A single `docker compose up` starts PostgreSQL, Redis, the API, migrations and both web apps

<img src="https://cdn.simpleicons.org/angular/636c76/8a939e" height="18" alt="Angular" title="Angular">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/636c76/8a939e" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/fastapi/636c76/8a939e" height="18" alt="FastAPI" title="FastAPI">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql/636c76/8a939e" height="18" alt="PostgreSQL" title="PostgreSQL">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/redis/636c76/8a939e" height="18" alt="Redis" title="Redis">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/celery/636c76/8a939e" height="18" alt="Celery" title="Celery">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/firebase/636c76/8a939e" height="18" alt="Firebase" title="Firebase">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/nx/636c76/8a939e" height="18" alt="Nx" title="Nx">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/docker/636c76/8a939e" height="18" alt="Docker" title="Docker">

### GuardGo

A mobile app for security staffing. Clients request guards, security providers assign them and guards manage their shifts.

- Separate flows for clients, providers and guards, each with its own onboarding
- Guard requests with schedules, shift tracking and guard reviews
- Account verification, with review and blocked states
- Push notifications, light and dark themes that match the web client, and signed Android release builds

<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/636c76/8a939e" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss/636c76/8a939e" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/firebase/636c76/8a939e" height="18" alt="Firebase" title="Firebase">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript/636c76/8a939e" height="18" alt="TypeScript" title="TypeScript">

### Orion Intelligence Mobile

The iOS and Android app for the Orion Intelligence platform, in active development.

- Sign-in with two-factor authentication, email verification, password reset and account recovery
- Sessions restore at launch and refresh before the 30-minute token expires, with tokens stored in the iOS Keychain and Android Keystore
- Only a rejected token signs a user out, so going offline or a server error never does
- Role-gated account settings for passwords, two-factor setup and account deletion

<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/636c76/8a939e" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss/636c76/8a939e" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript/636c76/8a939e" height="18" alt="TypeScript" title="TypeScript">

### SubKeyStore

A storefront and seller panel for a digital-tools reseller.

- A public catalog where customers place orders through WhatsApp
- A private seller panel for suppliers, costs and leads
- Custom roles with view, add, edit and delete permissions, plus team invites
- Server-rendered with React Router, an Express API and Prisma on PostgreSQL

<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="18" alt="React" title="React">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/express/636c76/8a939e" height="18" alt="Express" title="Express">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/prisma/636c76/8a939e" height="18" alt="Prisma" title="Prisma">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql/636c76/8a939e" height="18" alt="PostgreSQL" title="PostgreSQL">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss/636c76/8a939e" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript/636c76/8a939e" height="18" alt="TypeScript" title="TypeScript">

### Al-Hamd CMS

A school management system with a staff portal, a student portal and a public landing site, all on one backend.

- Class attendance for staff to mark each day
- Monthly fee challans with due dates and partial payments
- Staff salary records
- React portals on an Express and Prisma API

<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="18" alt="React" title="React">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/vite/636c76/8a939e" height="18" alt="Vite" title="Vite">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/express/636c76/8a939e" height="18" alt="Express" title="Express">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/prisma/636c76/8a939e" height="18" alt="Prisma" title="Prisma">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql/636c76/8a939e" height="18" alt="PostgreSQL" title="PostgreSQL">

<br>

## Open source

| Project | What it is | Built with |
|---|---|---|
| [**ResuCraft**](https://resucraft-client.vercel.app) | Resume builder with its own client and API server ([client](https://github.com/Liaqat-dev/resucraft-client), [server](https://github.com/Liaqat-dev/resucraft-server)) | TypeScript, Node.js |
| [**Apex Plus**](https://apex-plus.vercel.app) | Static website, live on Vercel ([code](https://github.com/Liaqat-dev/apex-PLUS)) | HTML, CSS |
| [**Portfolio**](https://liaqat-dev-portfolio.vercel.app) | My personal site ([code](https://github.com/Liaqat-dev/liaqat-dev-portfolio)) | TypeScript |
| [**RISEBLOG**](https://github.com/Liaqat-dev/RISEBLOG) | Blogging platform | TypeScript |
| [**ImgToWebp**](https://github.com/Liaqat-dev/ImgToWebp) | Converts images to WebP | JavaScript |

<br>

## Stack by layer

| Layer | Tools |
|---|---|
| Interface | <img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="14" alt="React" title="React">&nbsp;React&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/angular/636c76/8a939e" height="14" alt="Angular" title="Angular">&nbsp;Angular&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/react/636c76/8a939e" height="14" alt="React Native" title="React Native">&nbsp;React&nbsp;Native&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/636c76/8a939e" height="14" alt="Expo" title="Expo">&nbsp;Expo&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss/636c76/8a939e" height="14" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;Tailwind&nbsp;CSS&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/vite/636c76/8a939e" height="14" alt="Vite" title="Vite">&nbsp;Vite |
| API | <img src="https://cdn.simpleicons.org/nodedotjs/636c76/8a939e" height="14" alt="Node.js" title="Node.js">&nbsp;Node.js&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/express/636c76/8a939e" height="14" alt="Express" title="Express">&nbsp;Express&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/fastapi/636c76/8a939e" height="14" alt="FastAPI" title="FastAPI">&nbsp;FastAPI&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/laravel/636c76/8a939e" height="14" alt="Laravel" title="Laravel">&nbsp;Laravel |
| Data | <img src="https://cdn.simpleicons.org/postgresql/636c76/8a939e" height="14" alt="PostgreSQL" title="PostgreSQL">&nbsp;PostgreSQL&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/mongodb/636c76/8a939e" height="14" alt="MongoDB" title="MongoDB">&nbsp;MongoDB&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/prisma/636c76/8a939e" height="14" alt="Prisma" title="Prisma">&nbsp;Prisma&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/redis/636c76/8a939e" height="14" alt="Redis" title="Redis">&nbsp;Redis&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/firebase/636c76/8a939e" height="14" alt="Firebase" title="Firebase">&nbsp;Firebase |
| Shipping | <img src="https://cdn.simpleicons.org/docker/636c76/8a939e" height="14" alt="Docker" title="Docker">&nbsp;Docker&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/nx/636c76/8a939e" height="14" alt="Nx" title="Nx">&nbsp;Nx&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/vercel/636c76/8a939e" height="14" alt="Vercel" title="Vercel">&nbsp;Vercel&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/vitest/636c76/8a939e" height="14" alt="Vitest" title="Vitest">&nbsp;Vitest&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/cypress/636c76/8a939e" height="14" alt="Cypress" title="Cypress">&nbsp;Cypress&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/git/636c76/8a939e" height="14" alt="Git" title="Git">&nbsp;Git |
| Languages | <img src="https://cdn.simpleicons.org/typescript/636c76/8a939e" height="14" alt="TypeScript" title="TypeScript">&nbsp;TypeScript&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/javascript/636c76/8a939e" height="14" alt="JavaScript" title="JavaScript">&nbsp;JavaScript&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/python/636c76/8a939e" height="14" alt="Python" title="Python">&nbsp;Python&nbsp;&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/php/636c76/8a939e" height="14" alt="PHP" title="PHP">&nbsp;PHP |

<br>

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg">
  <img alt="Contribution activity over the last year, by week and by day of the week" src="assets/activity-light.svg" width="100%">
</picture>

<br>

## Contact

I'm open to freelance projects and full-time roles.

<img src="https://api.iconify.design/lucide/linkedin.svg?color=%238a939e" height="16" alt="">&nbsp; [linkedin.com/in/dev-liaqat-ali](https://www.linkedin.com/in/dev-liaqat-ali)<br>
<img src="https://api.iconify.design/lucide/globe.svg?color=%238a939e" height="16" alt="">&nbsp; [liaqat-dev-portfolio.vercel.app](https://liaqat-dev-portfolio.vercel.app)
