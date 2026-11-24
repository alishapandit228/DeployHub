// @vitest-environment jsdom
import React from 'react'
import {render,screen} from '@testing-library/react'
import {describe,it,expect} from 'vitest'
import {AxiosError} from 'axios'
import {message} from './client'
import {Problem} from './problem'
describe('API errors',()=>{
  it('renders server validation feedback',()=>{
    const e=new AxiosError('invalid')
    Object.assign(e,{response:{data:{detail:[{loc:['body','port'],msg:'too small'}]}}})
    render(<Problem error={e}/>)
    expect(screen.getByRole('alert').textContent).toBe('port too small')
  })
  it('reports a connection error',()=>expect(message(new Error('Offline'))).toBe('Offline'))
})
