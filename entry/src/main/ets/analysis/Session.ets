import { Analyzer } from './Analyzer'

// One active task owns the result. Cancellation also invalidates non-abortable work such as image encoding.
export class Session {
  private generation: number = 0
  private task?: Analyzer

  start(): number {
    this.cancel()
    return this.generation
  }

  attach(task: Analyzer): void {
    this.task = task
  }

  owns(ticket: number): boolean {
    return ticket === this.generation
  }

  cancel(): void {
    this.generation++
    const task = this.task
    this.task = undefined
    task?.cancel()
  }
}
