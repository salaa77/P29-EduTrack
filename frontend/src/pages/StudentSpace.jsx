import { Navigate, useLocation } from 'react-router-dom'

export default function StudentSpace() {
  const { search } = useLocation()
  return <Navigate replace to={'/progress' + search} />
}
