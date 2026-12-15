// Encrypts the private fields file for the NT Business Finder.
// Run on your own computer (Node 20+):  node encrypt-private.mjs private-fields.json
// It asks for a password, then writes private.enc next to this script.
// Commit private.enc only; never commit private-fields.json or the password.
import {readFileSync,writeFileSync} from 'node:fs';
import {webcrypto as c} from 'node:crypto';
import readline from 'node:readline/promises';
const src=process.argv[2]; if(!src){console.error('Usage: node encrypt-private.mjs private-fields.json');process.exit(1)}
const rl=readline.createInterface({input:process.stdin,output:process.stdout});
const pw=await rl.question('Password (use a long one): '); rl.close();
if(pw.length<12){console.error('Use at least 12 characters.');process.exit(1)}
const salt=c.getRandomValues(new Uint8Array(16)), iv=c.getRandomValues(new Uint8Array(12)), iter=600000;
const base=await c.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
const key=await c.subtle.deriveKey({name:'PBKDF2',salt,iterations:iter,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt']);
const ct=new Uint8Array(await c.subtle.encrypt({name:'AES-GCM',iv},key,readFileSync(src)));
const b=u=>Buffer.from(u).toString('base64');
writeFileSync(new URL('./private.enc',import.meta.url),JSON.stringify({salt:b(salt),iv:b(iv),iter,ct:b(ct)}));
console.log('Wrote private.enc');
