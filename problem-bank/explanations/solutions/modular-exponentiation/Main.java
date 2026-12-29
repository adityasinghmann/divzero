import java.io.*;
import java.util.*;

public class Main {
    static long power(long base, long exp, long mod) {
        //@ start
        long result = 1 % mod;
        base %= mod;
        while (exp > 0) {
            //@ use
            if (exp % 2 == 1) result = result * base % mod;
            //@ square
            base = base * base % mod;
            exp /= 2;
        //@ -
        }
        //@ done
        return result;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        long base = Long.parseLong(in.readLine().trim());
        long exp = Long.parseLong(in.readLine().trim());
        long mod = Long.parseLong(in.readLine().trim());
        System.out.println(power(base, exp, mod));
    //@ -
    }
}
