#ifndef _STDLIB_H
#define _STDLIB_H
#include <stddef.h>
void *malloc(size_t); void free(void*); void *calloc(size_t,size_t); void *realloc(void*,size_t); void exit(int); void abort(void); int abs(int); int atoi(const char*);
#define RAND_MAX 32767
int rand(void); void srand(unsigned);
#endif
