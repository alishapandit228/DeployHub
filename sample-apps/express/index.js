const app = require('express')(); app.get('/', (_, res) => res.json({framework:'express'})); app.listen(Number(process.env.PORT), '0.0.0.0');
