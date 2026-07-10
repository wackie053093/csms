import React from 'react'
import ReactDOM from 'react-dom/client'
import { HelmetProvider } from 'react-helmet-async'
import { Provider as ReduxProvider } from 'react-redux'
import App from './App.tsx'
import './index.css'
import { store } from './store'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <HelmetProvider>
      <ReduxProvider store={store}>
        <App />
      </ReduxProvider>
    </HelmetProvider>
  </React.StrictMode>,
)
