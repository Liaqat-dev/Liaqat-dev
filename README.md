<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img alt="Liaqat Ali, full-stack developer in Lahore. A replay from Dispatch Engine: a driver accepts an order on the phone, the API logs each call, the database row updates and the map tracks the delivery." src="assets/banner-light.svg" width="100%">
</picture>

<br>

I'm a full-stack developer in Lahore, Pakistan. I take products from an empty repository to a deployed app, on the web and on phones. On most projects I own every layer: I design the database schema, write the API, build the web and mobile interfaces on top of it, then set up the builds and deploys that ship it.

My recent work includes a multi-tenant delivery dispatch system, two mobile apps, a reseller storefront and a school management system. I'm currently building the Orion Intelligence mobile app. Sign-in and sessions are done, and the home screen and global search are next.

<br>

## Selected work

These are private client and product repositories, so I describe them here instead of linking to them.

### <img src="https://api.iconify.design/lucide/truck.svg?color=%23F97316" width="24" height="24" align="top" alt="">&nbsp; Dispatch Engine

A multi-tenant delivery dispatch system. Dispatchers assign and track orders, customers follow their delivery on a public tracking page and drivers work from a mobile app.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scene-dispatch-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/scene-dispatch-light.svg">
  <img alt="Replay: a dispatcher publishes order 1043, Celery offers it to online drivers, a driver accepts it and the customer tracks it live" src="assets/scene-dispatch-light.svg" width="100%">
</picture>

- Four apps in one Nx monorepo: an Angular dispatcher console, an Angular public tracking site, a React Native driver app and a FastAPI backend
- Shared TypeScript domain types, API contracts and a typed HTTP client used by every app
- Background jobs on Redis and Celery, and push notifications to drivers through Firebase Cloud Messaging
- A single `docker compose up` starts PostgreSQL, Redis, the API, migrations and both web apps

<img src="https://cdn.simpleicons.org/angular/DD0031" width="18" height="18" alt="Angular" title="Angular">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/react" width="18" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/_/white" width="18" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/fastapi" width="18" height="18" alt="FastAPI" title="FastAPI">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql" width="18" height="18" alt="PostgreSQL" title="PostgreSQL">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/redis" width="18" height="18" alt="Redis" title="Redis">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/celery" width="18" height="18" alt="Celery" title="Celery">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/firebase" width="18" height="18" alt="Firebase" title="Firebase">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/nx/_/white" width="18" height="18" alt="Nx" title="Nx">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/docker" width="18" height="18" alt="Docker" title="Docker">

### <img src="https://api.iconify.design/lucide/shield-check.svg?color=%2322C55E" width="24" height="24" align="top" alt="">&nbsp; GuardGo

A mobile app for security staffing. Clients request guards, security providers assign them and guards manage their shifts.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scene-guardgo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/scene-guardgo-light.svg">
  <img alt="Replay: a guard checks in inside the site geofence, the client confirms the arrival and the guard starts the shift" src="assets/scene-guardgo-light.svg" width="100%">
</picture>

- Separate flows for clients, providers and guards, each with its own onboarding
- Guard requests with schedules, shift tracking and guard reviews
- Account verification, with review and blocked states
- Push notifications, light and dark themes that match the web client, and signed Android release builds

<img src="https://cdn.simpleicons.org/react" width="18" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/_/white" width="18" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss" width="18" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/firebase" width="18" height="18" alt="Firebase" title="Firebase">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript" width="18" height="18" alt="TypeScript" title="TypeScript">

### <img src="https://api.iconify.design/lucide/radar.svg?color=%233B82F6" width="24" height="24" align="top" alt="">&nbsp; Orion Intelligence Mobile

The iOS and Android app for the Orion Intelligence platform, in active development.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scene-orion-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/scene-orion-light.svg">
  <img alt="Replay: sign-in asks for a two-factor code, the token is saved to the Keychain and refreshed before the 30-minute expiry" src="assets/scene-orion-light.svg" width="100%">
</picture>

- Sign-in with two-factor authentication, email verification, password reset and account recovery
- Sessions restore at launch and refresh before the 30-minute token expires, with tokens stored in the iOS Keychain and Android Keystore
- Only a rejected token signs a user out, so going offline or a server error never does
- Role-gated account settings for passwords, two-factor setup and account deletion

<img src="https://cdn.simpleicons.org/react" width="18" height="18" alt="React Native" title="React Native">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/expo/_/white" width="18" height="18" alt="Expo" title="Expo">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss" width="18" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript" width="18" height="18" alt="TypeScript" title="TypeScript">

### <img src="https://api.iconify.design/lucide/store.svg?color=%2314B8A6" width="24" height="24" align="top" alt="">&nbsp; SubKeyStore

A storefront and seller panel for a digital-tools reseller.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scene-subkeystore-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/scene-subkeystore-dark.svg">
  <img alt="Replay: a customer picks a plan and orders on WhatsApp, the server counts the click and redirects, and the seller sees it in the panel" src="assets/scene-subkeystore-dark.svg" width="100%">
</picture>

- A public catalog where customers place orders through WhatsApp
- A private seller panel for suppliers, costs and leads
- Custom roles with view, add, edit and delete permissions, plus team invites
- Server-rendered with React Router, an Express API and Prisma on PostgreSQL

<img src="https://cdn.simpleicons.org/react" width="18" height="18" alt="React" title="React">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/express/_/white" width="18" height="18" alt="Express" title="Express">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/prisma/_/white" width="18" height="18" alt="Prisma" title="Prisma">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql" width="18" height="18" alt="PostgreSQL" title="PostgreSQL">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/tailwindcss" width="18" height="18" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/typescript" width="18" height="18" alt="TypeScript" title="TypeScript">

### <img src="https://api.iconify.design/lucide/graduation-cap.svg?color=%23E5484D" width="24" height="24" align="top" alt="">&nbsp; Al-Hamd CMS

A school management system with a staff portal, a student portal and a public landing site, all on one backend.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scene-alhamd-light.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/scene-alhamd-light.svg">
  <img alt="Replay: a teacher marks attendance for ICS 11, Express upserts one Attendance row per student, and the student sees it on their portal" src="assets/scene-alhamd-light.svg" width="100%">
</picture>

- Class attendance for staff to mark each day
- Monthly fee challans with due dates and partial payments
- Staff salary records
- React portals on an Express and Prisma API

<img src="https://cdn.simpleicons.org/react" width="18" height="18" alt="React" title="React">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/vite" width="18" height="18" alt="Vite" title="Vite">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/express/_/white" width="18" height="18" alt="Express" title="Express">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/prisma/_/white" width="18" height="18" alt="Prisma" title="Prisma">&nbsp;&nbsp;<img src="https://cdn.simpleicons.org/postgresql" width="18" height="18" alt="PostgreSQL" title="PostgreSQL">

### <img src="https://api.iconify.design/lucide/image.svg?color=%230EA5E9" width="24" height="24" align="top" alt="">&nbsp; FrameViper

[FrameViper](https://frameviper.com) is a free set of image tools with no sign-up. Edit, convert and compress pictures, and make passport or visa photos for 28 documents. Most tools run in your browser, so your files stay on your device. Background removal and some PDF tools use our server.

<br>

## Open source

| Project | What it is | Built with |
|---|---|---|
| <img src="https://api.iconify.design/lucide/file-user.svg?color=%230EA5E9" width="18" height="18" align="top" alt="">&nbsp;[**ResuCraft**](https://resucraft-client.vercel.app) | Resume builder with its own client and API server ([client](https://github.com/Liaqat-dev/resucraft-client), [server](https://github.com/Liaqat-dev/resucraft-server)) | TypeScript, Node.js |
| <img src="https://api.iconify.design/lucide/globe.svg?color=%236366F1" width="18" height="18" align="top" alt="">&nbsp;[**Apex Plus**](https://apex-plus.vercel.app) | Static website, live on Vercel ([code](https://github.com/Liaqat-dev/apex-PLUS)) | HTML, CSS |
| <img src="https://api.iconify.design/lucide/user-round.svg?color=%23F59E0B" width="18" height="18" align="top" alt="">&nbsp;[**Portfolio**](https://liaqat-dev-portfolio.vercel.app) | My personal site ([code](https://github.com/Liaqat-dev/liaqat-dev-portfolio)) | TypeScript |
| <img src="https://api.iconify.design/lucide/pen-line.svg?color=%23EC4899" width="18" height="18" align="top" alt="">&nbsp;[**RISEBLOG**](https://github.com/Liaqat-dev/RISEBLOG) | Blogging platform | TypeScript |
| <img src="https://api.iconify.design/lucide/image.svg?color=%2310B981" width="18" height="18" align="top" alt="">&nbsp;[**ImgToWebp**](https://github.com/Liaqat-dev/ImgToWebp) | Converts images to WebP | JavaScript |

<br>

## Stack by layer

| Interface | API | Data | Shipping | Languages |
|---|---|---|---|---|
| <img src="https://cdn.simpleicons.org/react" width="16" height="16" alt="React" title="React">&nbsp;React<br><img src="https://cdn.simpleicons.org/angular/DD0031" width="16" height="16" alt="Angular" title="Angular">&nbsp;Angular<br><img src="https://cdn.simpleicons.org/react" width="16" height="16" alt="React Native" title="React Native">&nbsp;React&nbsp;Native<br><img src="https://cdn.simpleicons.org/expo/_/white" width="16" height="16" alt="Expo" title="Expo">&nbsp;Expo<br><img src="https://cdn.simpleicons.org/tailwindcss" width="16" height="16" alt="Tailwind CSS" title="Tailwind CSS">&nbsp;Tailwind&nbsp;CSS<br><img src="https://cdn.simpleicons.org/vite" width="16" height="16" alt="Vite" title="Vite">&nbsp;Vite | <img src="https://cdn.simpleicons.org/nodedotjs" width="16" height="16" alt="Node.js" title="Node.js">&nbsp;Node.js<br><img src="https://cdn.simpleicons.org/express/_/white" width="16" height="16" alt="Express" title="Express">&nbsp;Express<br><img src="https://cdn.simpleicons.org/fastapi" width="16" height="16" alt="FastAPI" title="FastAPI">&nbsp;FastAPI<br><img src="https://cdn.simpleicons.org/laravel" width="16" height="16" alt="Laravel" title="Laravel">&nbsp;Laravel | <img src="https://cdn.simpleicons.org/postgresql" width="16" height="16" alt="PostgreSQL" title="PostgreSQL">&nbsp;PostgreSQL<br><img src="https://cdn.simpleicons.org/mongodb" width="16" height="16" alt="MongoDB" title="MongoDB">&nbsp;MongoDB<br><img src="https://cdn.simpleicons.org/prisma/_/white" width="16" height="16" alt="Prisma" title="Prisma">&nbsp;Prisma<br><img src="https://cdn.simpleicons.org/redis" width="16" height="16" alt="Redis" title="Redis">&nbsp;Redis<br><img src="https://cdn.simpleicons.org/firebase" width="16" height="16" alt="Firebase" title="Firebase">&nbsp;Firebase | <img src="https://cdn.simpleicons.org/docker" width="16" height="16" alt="Docker" title="Docker">&nbsp;Docker<br><img src="https://cdn.simpleicons.org/nx/_/white" width="16" height="16" alt="Nx" title="Nx">&nbsp;Nx<br><img src="https://cdn.simpleicons.org/vercel/_/white" width="16" height="16" alt="Vercel" title="Vercel">&nbsp;Vercel<br><img src="https://cdn.simpleicons.org/vitest" width="16" height="16" alt="Vitest" title="Vitest">&nbsp;Vitest<br><img src="https://cdn.simpleicons.org/cypress" width="16" height="16" alt="Cypress" title="Cypress">&nbsp;Cypress<br><img src="https://cdn.simpleicons.org/git" width="16" height="16" alt="Git" title="Git">&nbsp;Git | <img src="https://cdn.simpleicons.org/typescript" width="16" height="16" alt="TypeScript" title="TypeScript">&nbsp;TypeScript<br><img src="https://cdn.simpleicons.org/javascript" width="16" height="16" alt="JavaScript" title="JavaScript">&nbsp;JavaScript<br><img src="https://cdn.simpleicons.org/python" width="16" height="16" alt="Python" title="Python">&nbsp;Python<br><img src="https://cdn.simpleicons.org/php" width="16" height="16" alt="PHP" title="PHP">&nbsp;PHP |

<br>

## Activity

Both update every day from my public GitHub contributions.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/calendar-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/calendar-light.svg">
  <img alt="Contribution calendar for the last year, one square per day" src="assets/calendar-light.svg" width="100%">
</picture>

<br><br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg">
  <img alt="Contribution activity over the last year, by week and by day of the week" src="assets/activity-light.svg" width="100%">
</picture>

<br>

## Contact

I'm open to freelance projects and full-time roles.

<img src="https://api.iconify.design/lucide/linkedin.svg?color=%230A66C2" width="16" height="16" alt="">&nbsp; [linkedin.com/in/dev-liaqat-ali](https://www.linkedin.com/in/dev-liaqat-ali)<br>
<img src="https://api.iconify.design/lucide/globe.svg?color=%23F59E0B" width="16" height="16" alt="">&nbsp; [liaqat-dev-portfolio.vercel.app](https://liaqat-dev-portfolio.vercel.app)
