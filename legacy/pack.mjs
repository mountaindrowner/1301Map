import {build} from 'esbuild';
import fs from 'node:fs';
const js=(await build({entryPoints:['main.js'],bundle:true,minify:true,write:false})).outputFiles[0].text;
fs.writeFileSync('Preview.html',fs.readFileSync('index.html','utf8').replace(/<script.*?<\/script>/,()=>'<script>'+js.replaceAll('</script','<\\/script')+'</script>'));
