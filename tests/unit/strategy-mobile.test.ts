import { it } from 'vitest';
import { POLICIES } from '../../src/sim/policies';
import { standing } from './standing';

it(`${POLICIES[2].name} lights the street, keeps every ledger, and stays standing for nine days`, () => standing(POLICIES[2]));
