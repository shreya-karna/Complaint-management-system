import express from 'express'
import cors from 'cors'
import dotenv from 'dotenv'

import connectDatabase from './config/database.js'
import complaintRoutes from './routes/complaintRoutes.js'
import departmentRoutes from './routes/departmentRoutes.js'
import categoryRoutes from './routes/categoryRoutes.js'
import userRoutes from './routes/userRoutes.js'
import notificationRoutes from './routes/notificationRoutes.js'
import aiRoutes from './routes/aiRoutes.js'
import feedbackRoutes from './routes/feedbackRoutes.js'

dotenv.config()

const app = express()
const allowedOrigins = (process.env.CLIENT_ORIGIN || 'http://localhost:5173')
  .split(',')
  .map((origin) => origin.trim())
  .filter(Boolean)

app.disable('x-powered-by')
app.use(cors({ origin: allowedOrigins }))
app.use(express.json({ limit: '1mb' }))

app.use('/api/ai', aiRoutes)
app.use('/uploads', express.static('uploads'))
app.use('/api/feedback', feedbackRoutes)

app.get('/api/health', (req, res) => {
  res.json({ success: true, message: 'Complaint Management API is running.' })
})

app.use('/api/complaints', complaintRoutes)
app.use('/api/notifications', notificationRoutes)
app.use('/api/departments', departmentRoutes)
app.use('/api/categories', categoryRoutes)
app.use('/api/users', userRoutes)

app.use((error, req, res, next) => {
  if (res.headersSent) return next(error)
  console.error('Unhandled API error:', error)
  return res.status(error.status || 500).json({
    success: false,
    message: error.status ? error.message : 'An unexpected server error occurred.',
  })
})

const PORT = process.env.PORT || 5000

const startServer = async () => {
  await connectDatabase()
  app.listen(PORT, () => {
    console.log(`Complaint Management API listening on port ${PORT}`)
  })
}

startServer().catch((error) => {
  console.error('Server startup failed:', error)
  process.exit(1)
})

export default app
