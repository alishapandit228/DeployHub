import React from 'react'
import {message} from './client'
export function Problem({error}:{error:unknown}){
  return error?<p role="alert" className="error">{message(error)}</p>:null
}
