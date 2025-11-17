import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
  Calendar,
  Brain,
  DollarSign,
  Heart,
  Target,
  Clock,
  Menu,
} from 'lucide-react'

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation()

  const navigation = [
    { name: 'Dashboard', href: '/', icon: Menu },
    { name: 'Timeline', href: '/timeline', icon: Clock },
    { name: 'AI Planner', href: '/planner', icon: Calendar },
    { name: 'Knowledge', href: '/knowledge', icon: Brain },
    { name: 'Financial', href: '/financial', icon: DollarSign },
    { name: 'Health', href: '/health', icon: Heart },
    { name: 'Goals', href: '/goals', icon: Target },
  ]

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold bg-gradient-to-r from-primary-400 to-primary-600 bg-clip-text text-transparent">
                LifeOS
              </h1>
              <span className="ml-3 text-sm text-slate-400">
                Your life, elevated through intelligence
              </span>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <nav className="w-64 bg-slate-800 min-h-screen border-r border-slate-700">
          <div className="px-4 py-6 space-y-1">
            {navigation.map((item) => {
              const isActive = location.pathname === item.href
              const Icon = item.icon

              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`
                    flex items-center px-4 py-3 rounded-lg transition-colors
                    ${
                      isActive
                        ? 'bg-primary-600 text-white'
                        : 'text-slate-300 hover:bg-slate-700 hover:text-white'
                    }
                  `}
                >
                  <Icon className="w-5 h-5 mr-3" />
                  <span className="font-medium">{item.name}</span>
                </Link>
              )
            })}
          </div>
        </nav>

        {/* Main Content */}
        <main className="flex-1 p-8">
          <div className="max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
    </div>
  )
}
